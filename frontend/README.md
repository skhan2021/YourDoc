# YourDoc frontend

React app (Mo). The backend runs at http://localhost:5000. See `backend/README.md` for the endpoints and the result format.

Quick check that the API is up:

```js
fetch("http://localhost:5000/api/sample")
  .then((r) => r.json())
  .then((data) =>
    fetch("http://localhost:5000/api/compare", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(data),
    })
  )
  .then((r) => r.json())
  .then(console.log);
```
