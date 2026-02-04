### Approach

The system starts crawling from the provided `start_url` and builds a raw internal-link graph using `Breadth First Search (BFS)`.

- Only links belonging to the same domain are collected
- From this graph, links that appear on most pages are identified as **global navigation links** (Login, Register, Cart, etc.)
- These global links are separated and **excluded** while building user flows to reduce noise
- An **entry page** is selected (page with zero incoming links)
- A single **meaningful user flow** is generated using greedy traversal starting from the entry page
- URLs are converted into **human-readable labels** before returning the result

### Algorithm

1. **Crawl website using BFS** and build graph `G`
2. **Count incoming links**: For every edge `u → v` in `G`, increment `incoming[v]`
3. **Identify global navigation**:
   - For every page `v`:
     - If `appear(v) / total_pages ≥ threshold` → mark as global navigation
4. **Find entry page**:
   - Page with `incoming = 0`, else first page
5. **Initialize**: `flow = [entry]`
6. **While true**:
   - `candidates = neighbors(current)` excluding visited and global nav
   - If `candidates` empty → **stop**
   - Choose `next = candidate` with **maximum outdegree**
   - Append `next` to `flow`
7. **Convert URLs to labels** and return result

### Input Example
```json
    {
        "start_url": "https://example.com/",
        "auth": {
            "username": "string",
            "password": "string",
            "token": "string"
        },
        "constraints": {
            "max_depth": 3,
            "max_pages": 30
        }
    }
```

### Output Example
```json
{
  "entry": "Home",
  "globalNavigation": [
    { "url": "https://example.com/login", "label": "Login" },
    { "url": "https://example.com/cart", "label": "Cart" }
  ],
  "userFlows": [
    {
      "id": "main",
      "label": "Start",
      "steps": [
        { "url": "https://example.com/", "label": "Home" },
        { "url": "https://example.com/catalogue", "label": "Catalogue" },
        { "url": "https://example.com/category/books", "label": "Category" },
        { "url": "https://example.com/book/123", "label": "Book detail" }
      ]
    }
  ]
}
```
### Time Complexity
- V = number of pages
- E = number of links

```java
    Crawling               : O(V + E)
    Global Nav Detection   : O(V + E)
    Flow Construction      : O(V + E)

    Overall Complexity     : O(V + E)
```