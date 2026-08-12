---
category: 计算机网络
tags: [缓存, HTTP缓存, 强缓存, 协商缓存, 性能优化]
difficulty: 中
---

## 请详细解释浏览器的 HTTP 缓存策略：强缓存和协商缓存的区别与配合

HTTP 缓存是前端性能优化的核心手段，合理利用缓存可以大幅减少网络请求、加快页面加载。请详细说明强缓存（Cache-Control / Expires）和协商缓存（ETag / Last-Modified）的工作原理、相关 HTTP 头部字段的含义、缓存决策流程图，以及实际项目中的缓存策略最佳实践。

### 参考答案

**HTTP 缓存策略分类**：

**1. 强缓存（Strong Cache）**：浏览器不向服务器发送请求，直接使用本地缓存。
- `Expires`（HTTP/1.0）：指定资源过期的绝对时间（GMT 格式）。缺点是依赖客户端时间，可能不准确。
- `Cache-Control`（HTTP/1.1，优先使用）：
  - `max-age=N`：资源在 N 秒内有效（相对时间，优于 Expires）。
  - `public`：可被任何中间节点（CDN、代理）缓存。
  - `private`：仅浏览器可缓存，CDN 不缓存（适用于个性化内容）。
  - `no-cache`：每次使用前需验证（进入协商缓存流程）。
  - `no-store`：禁止缓存，完全不存储。
  - `immutable`：资源内容永不变更，即使强制刷新也不重新验证。

**2. 协商缓存（Negotiation Cache）**：浏览器发送请求，服务器判断资源是否修改，未修改则返回 304 Not Modified。
- `Last-Modified / If-Modified-Since`：基于资源最后修改时间。
  - 服务器响应头 `Last-Modified: Tue, 01 Jan 2024 00:00:00 GMT`
  - 浏览器下次请求头 `If-Modified-Since: Tue, 01 Jan 2024 00:00:00 GMT`
  - 服务器比对，未修改返回 304，修改则返回 200 + 新资源。
  - 缺陷：时间精度为秒级；文件内容未变但 mtime 变化时失效。
- `ETag / If-None-Match`（优先使用）：基于资源内容的哈希值（如文件 MD5）。
  - 服务器响应头 `ETag: "abc123"`
  - 浏览器下次请求头 `If-None-Match: "abc123"`
  - 服务器比对 ETag，未变返回 304。
  - 优势：精确到内容级别，不受时间精度和修改时间变化影响。

**缓存决策流程**：
1. 检查强缓存：`Cache-Control: max-age` 未过期 → 直接使用缓存（200 from disk/memory cache）。
2. 强缓存过期 → 发送请求，携带 `If-None-Match` 和/或 `If-Modified-Since`。
3. 服务器判断资源未变 → 返回 304 Not Modified，浏览器续用缓存并更新过期时间。
4. 资源已变 → 返回 200 OK + 新资源。

**最佳实践**：
- **HTML 文件**：`Cache-Control: no-cache`（或短期 max-age），确保及时更新。
- **带 Hash 的静态资源**（`app.a1b2c3.js`、`style.d4e5f6.css`）：`Cache-Control: max-age=31536000, immutable`，永久缓存。
- **不带 Hash 的资源**：使用协商缓存，配合 `max-age` 短期强缓存。

### 考查要点

- Expires 与 Cache-Control 的区别和优先级
- ETag 与 Last-Modified 的优先级和各自优劣
- 304 响应与 200 (from cache) 的来源区别
- `no-cache` 和 `no-store` 的语义差异
- 缓存位置：Memory Cache、Disk Cache、Service Worker 的优先级
- 带 hash 静态资源 + 永久强缓存的工程最佳实践
