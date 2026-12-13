### API Route Matcher

Design and implement an in-memory API route matcher with these operations:
```perl
void register(String method, String routePattern, String permission);

String match(String method, String requestPath);
```

A route pattern may contain:

- Static segments: `/users/profile`
- Dynamic segments: `/users/{userId}`
- Dynamic segments: `/users/{userId}/orders`



Matching priority must be:
```sql
Static segment > Dynamic segment 
```

Example registrations:
```bash
GET /users/me                    	  → VIEW_SELF
GET /users/{userId}               	  → VIEW_USER
GET /users/{userId}/orders/{orderID}    → VIEW_ORDERS
POST /users                      	  → CREATE_USER
```

Expected results:
```bash
GET  /users/me                    → VIEW_SELF
GET  /users/123                   → VIEW_USER
GET  /users/123/orders/456        → VIEW_ORDERS
POST /users                       → CREATE_USER
DELETE /users/123                 → NO_MATCH
```

Requirements:

1. Implement `register()` and `match()`.
2. Support different permissions for different HTTP methods on the same route.
3. Ignore query parameters and trailing slashes.
4. Return `NO_MATCH` when no route matches.
5. Explain the time and space complexity.