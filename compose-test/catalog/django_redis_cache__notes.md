# Django + Redis Caching — Quick Revision Notes

A practical revision guide for setting up Redis caching in Django with Docker Compose.

## 1. What caching does

Caching stores frequently requested data in fast storage (Redis), so Django does not need to query PostgreSQL every time.

- **Cache hit:** The requested value exists in the cache.
- **Cache miss:** The value is missing; Django reads it from the database and can cache it.
- **TTL (time to live):** How long a cache key remains available before it expires.
- **Cache-aside:** The application checks the cache first, reads the database on a miss, then stores the result in the cache.

## 2. Run Redis with Docker Compose

Example `compose.yaml` (keep your existing `db` and `web` settings as appropriate):

```yaml
services:
  db:
    image: postgres:16
    environment:
      POSTGRES_DB: appdb
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: secret
    volumes:
      - pgdata:/var/lib/postgresql/data

  redis:
    image: redis:7

  web:
    build: .
    ports:
      - "8000:8000"
    volumes:
      - .:/app
    environment:
      REDIS_URL: redis://redis:6379/0

volumes:
  pgdata:
```

Remember:

- Compose services on the same default network can reach each other by **service name**.
- From Django, use `redis:6379`, not `localhost:6379`.
- `localhost` inside the `web` container means the `web` container itself.
- `6379` is Redis's container port. You do not need to publish it for Django-to-Redis communication.
- `redis` is the Compose service hostname; `0` is Redis's logical database number.

## 3. Install the Python Redis client

In `requirements.txt`:

```text
Django>=5.2,<5.3
psycopg[binary]>=3.2,<4
redis[hiredis]>5.0,<7
```

- `redis` (redis-py) is the Python client used by Django/Python to talk to the Redis server.
- `hiredis` is an optional, faster protocol parser. It is not the Redis server.
- The Redis server itself is supplied by the Docker image, such as `redis:7`.

After changing dependencies, rebuild the image:

```powershell
docker compose up -d --build
```

## 4. Configure Django's cache backend

In `config/settings.py`:

```python
import os

CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.redis.RedisCache",
        "LOCATION": os.environ.get("REDIS_URL", "redis://redis:6379/0"),
    }
}
```

The Redis URL format is:

```text
redis://HOST:PORT/DATABASE_NUMBER
```

For this setup:

- `redis` = Docker Compose service name.
- `6379` = Redis port inside the container.
- `0` = Redis logical database number.

Django cache defaults:

- `KEY_PREFIX = ""` (empty string)
- `VERSION = 1`

Django builds a key from the prefix, version, and your key. For example, `cache.set("hello", "world")` commonly creates a Redis key like `:1:hello`. Redis itself has a flat keyspace; RedisInsight may display colon-separated key names as virtual folders.

## 5. Basic cache operations

```python
from django.core.cache import cache

cache.set("greeting", "Hello", timeout=120)  # Store for 120 seconds
value = cache.get("greeting")                # Read; None if missing
cache.delete("greeting")                     # Delete
```

Useful methods:

| Method                                              | Purpose                                               |
| --------------------------------------------------- | ----------------------------------------------------- |
| `cache.get(key)`                                  | Retrieve a cached value; returns `None` if missing. |
| `cache.set(key, value, timeout=seconds)`          | Store a value for a period.                           |
| `cache.delete(key)`                               | Remove a key.                                         |
| `cache.get_or_set(key, default, timeout=seconds)` | Get an existing value or set a default.               |

## 6. Cache-aside in a Django view

Example: cache a list of services.

```python
from django.core.cache import cache
from django.shortcuts import render
from django.views import View
from .models import Service
from .constants import CACHE_KEY


class ServiceList(View):
    def get(self, request):
        services = cache.get(CACHE_KEY)

        if services is None:  # Cache miss
            services = list(
                Service.objects.values("name", "price")
            )
            cache.set(CACHE_KEY, services, timeout=120)
        # Otherwise: cache hit; no database query is needed.

        return render(request, "services.html", {"services": services})
```

Example `services.html`:

```html
<h1>Services</h1>
<ul>
  {% for service in services %}
    <li>{{ service.name }} - NPR {{ service.price }}</li>
  {% endfor %}
</ul>
```

Why use `values()` and `list()`?

- `values("name", "price")` retrieves only the required fields as dictionaries.
- `list(...)` evaluates the QuerySet immediately, so the database read happens before caching.
- Simple lists/dictionaries are convenient cache values.

**Important:** Use `if services is None`, not `if not services`. An empty list `[]` can be a valid cached result. `if not services` would treat it as a cache miss on every request when the database has no services.

Prefer Django templates over building HTML with f-strings. Template variables are automatically HTML-escaped by default, helping protect against cross-site scripting (XSS).

## 7. Cache invalidation with Django signals

When a `Service` is saved or deleted, invalidate the cached list. The next request will read fresh data and repopulate the cache.

Example `signals.py`:

```python
from django.db import transaction
from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver
from django.core.cache import cache

from .constants import CACHE_KEY
from .models import Service


@receiver([post_save, post_delete], sender=Service)
def clear_service_cache(sender, **kwargs):
    transaction.on_commit(lambda: cache.delete(CACHE_KEY))
```

- `post_save` runs after a model instance is saved.
- `post_delete` runs after a model instance is deleted.
- `cache.delete()` invalidates the cached list.
- `transaction.on_commit()` schedules deletion after the database transaction commits. If the transaction rolls back, the callback does not run.

Make sure Django imports `signals.py` when the application starts. A common approach is the app config's `ready()` method:

```python
from django.apps import AppConfig


class ServicesConfig(AppConfig):
    name = "services"  # Use your actual app package name.

    def ready(self):
        from . import signals
```

Use the correct app config for your project and ensure that config is installed.

### Signal limitations

- `QuerySet.update()` does **not** call each model's `save()` and does not send `post_save`.
- Bulk updates can therefore leave cached data stale. Explicitly invalidate the cache after bulk updates.
- `QuerySet.delete()` sends delete signals, but does not call each instance's `delete()` method.
- Signals only cover the operations that trigger them. Other write paths must also invalidate affected cache keys.

## 8. What can go wrong?

- **Stale cache:** The database changes but the corresponding cache key is not invalidated.
- **Cache expiry:** A key expires after its TTL; the next request is a cache miss.
- **Cache stampede:** Many requests miss the same key at once and all query the database. Later, learn locking or another stampede-prevention strategy.
- **Redis unavailable:** Cache operations may fail; decide how your application should handle Redis outages.
- **Wrong key scope:** Shared keys can leak one user's data to another if user-specific data is cached without including the user/tenant in the key.
- **Sensitive information:** Avoid caching secrets or private data unless access controls, key design, and expiry are carefully considered.

Signals plus TTL are useful safeguards, but they do not guarantee perfect consistency in every possible concurrent-write scenario.

## 9. Useful commands

```powershell
# Build/rebuild images and start services
docker compose up -d --build

# List services/containers
docker compose ps

# Follow Django logs
docker compose logs -f web

# Open Django shell
docker compose exec web python manage.py shell

# Check installed client packages
docker compose exec web pip show redis
docker compose exec web pip show hiredis

# Open Redis CLI
docker compose exec redis redis-cli

# Scan keys (safer than KEYS * on a large production database)
docker compose exec redis redis-cli --scan

# Check a key's remaining TTL
docker compose exec redis redis-cli TTL ':1:hello'
```

Test Django's cache:

```powershell
docker compose exec web python manage.py shell -c "from django.core.cache import cache; cache.set('hello', 'Kathmandu', 60); print(cache.get('hello'))"
```

Expected output:

```text
Kathmandu
```

## 10. Complete flow to remember

1. A request reaches the Django view.
2. Django calls `cache.get(CACHE_KEY)`.
3. **Hit:** return the cached data.
4. **Miss:** query PostgreSQL, cache the result with a TTL, then return it.
5. A service is saved or deleted.
6. A signal schedules cache invalidation after the database transaction commits.
7. The next request misses the cache and repopulates it from PostgreSQL.

## Final mental model

- **PostgreSQL** stores the primary, durable application data.
- **Redis** stores cached copies for faster access.
- **redis-py** is the Python client that communicates with Redis.
- **Django's cache framework** provides the `get()`, `set()`, and `delete()` interface.
- **Signals** help invalidate cached data when model changes occur.
- **TTL** provides automatic expiry as a fallback.

Caching is an optimization, not the source of truth. PostgreSQL remains the source of truth for your services.
