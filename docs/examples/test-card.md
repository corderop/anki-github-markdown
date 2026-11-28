# What is a Python decorator?

A **decorator** is a function that _wraps_ another function to extend its behavior **_without_** modifying it. Calling `@decorator` is ~~magic~~ just syntactic sugar for `f = decorator(f)`.

Press <kbd>Ctrl</kbd> + <kbd>Alt</kbd> + <kbd>M</kbd> to toggle this card. Docs at https://docs.python.org/3/glossary.html#term-decorator, [PEP 318](https://peps.python.org/pep-0318/) or www.python.org.

## Key ideas

1. Functions are first-class objects
2. Closures capture the enclosing scope
   - The wrapper keeps a reference to `func`
   - Use `functools.wraps` to keep metadata
     - `__name__`
     - `__doc__`
3. Decorators can take arguments

### Checklist

- [x] Understand closures
- [x] Write a basic decorator
- [ ] Write a decorator with arguments
- [ ] Stack multiple decorators

#### Comparison

| Concept   |   Applied at    |             Example |
| :-------- | :-------------: | ------------------: |
| Decorator | Definition time |            `@cache` |
| Wrapper   |    Call time    | `wrapper(*a, **kw)` |
| ~~Macro~~ |      Never      |                 n/a |

##### Quote

> Simple is better than complex.
>
> > Nested quote with `inline code` and **bold**.

###### Smallest heading

---

## Code

```python
import functools
from typing import Callable


def retry(times: int = 3) -> Callable:
    """Retry the decorated function on ValueError."""

    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(times):
                try:
                    return func(*args, **kwargs)
                except ValueError as e:
                    print(f"Attempt {attempt + 1} failed: {e!r}\n")
            return None

        return wrapper

    return decorator


@retry(times=5)
class Fetcher:
    URL = r"^https?://\w+"
    enabled = True and not False
```

```javascript
// Same idea in JavaScript
const retry =
  (fn, times = 3) =>
  async (...args) => {
    for (let i = 0; i < times; i++) {
      try {
        return await fn(...args);
      } catch (err) {
        console.error(`Attempt ${i + 1}: ${err.message}`, /\d+/g);
      }
    }
    return null;
  };
```

```typescript
interface Card<T> {
  front: string;
  back: T | null;
}
```

```c
#include <stdio.h>

int main(void) {
    printf("Hello %d\n", 42);
    return 0;
}
```

```bash
#!/usr/bin/env bash
for file in *.md; do
  echo "Converting $file" && cp "$file" "${HOME}/backup/"
done
```

```html
<div class="markdown-body" data-id="1">
  <p>Hello &amp; welcome</p>
</div>
```

```css
.markdown-body .pl-k {
  color: #cf222e; /* keyword */
}
```

```json
{ "name": "anki", "version": 2, "enabled": true, "tags": null }
```

```yaml
deck: Python
tags: [decorators, closures]
```

```sql
SELECT id, front FROM cards WHERE deck = 'Python' ORDER BY id DESC LIMIT 10;
```

```diff
@@ -1,3 +1,3 @@
 def greet():
-    print("hi")
+    print("hello")
```

```unknownlang
Unknown language: no highlighting, <b>escaped</b> HTML.
```

```
No language at all.
```

    Indented code block.

## Raw HTML

<details>
<summary>Click to reveal the answer</summary>

`f = decorator(f)`

</details>

Line with a<br>manual break, an escaped \*asterisk\*, H<sub>2</sub>O and x<sup>2</sup>.

![Anki logo](https://apps.ankiweb.net/logo.png)

## Not supported (expected to render as text)

A footnote reference[^1] and an emoji :smile:.

[^1]: Footnotes are not enabled.
