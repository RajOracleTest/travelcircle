const express = require("express");
const path = require("path");

const app = express();
const port = process.env.PORT || 3000;
const publicDir = path.join(__dirname, "public");
const apiTarget = process.env.API_TARGET || "http://backend:8000";

app.use(express.static(publicDir));
app.use(express.json());

app.use("/api", async (req, res) => {
  const targetUrl = `${apiTarget}${req.originalUrl.replace(/^\/api/, "")}`;

  try {
    const response = await fetch(targetUrl, {
      method: req.method,
      headers: {
        "Content-Type": req.headers["content-type"] || "application/json"
      },
      body: ["GET", "HEAD"].includes(req.method) ? undefined : JSON.stringify(req.body)
    });

    const text = await response.text();
    res.status(response.status);
    res.type(response.headers.get("content-type") || "application/json");
    res.send(text);
  } catch (error) {
    res.status(502).json({ detail: "Backend API is unavailable" });
  }
});

app.get("/admin", (_req, res) => {
  res.redirect("/admin/");
});

app.get("*", (_req, res) => {
  res.sendFile(path.join(publicDir, "index.html"));
});

app.listen(port, () => {
  console.log(`Travel Circle frontend running on port ${port}`);
});
