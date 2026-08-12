---
category: 计算机网络
tags: [HTTP, 请求方法, 状态码, REST, 应用层]
difficulty: 易
---

## 请列举 HTTP 常用的请求方法及其语义，并说明常见的 HTTP 状态码分类及典型示例

HTTP 请求方法定义了客户端对资源的操作意图，状态码则反映了服务器处理请求的结果。请详细说明 GET、POST、PUT、DELETE、PATCH、HEAD、OPTIONS 等方法的使用场景与区别，并结合 RESTful 设计理念解释幂等性和安全性。同时说明 2xx、3xx、4xx、5xx 状态码的含义和典型码值。

### 参考答案

**常用 HTTP 请求方法**：

| 方法 | 语义 | 幂等性 | 安全性 | 典型场景 |
|------|------|--------|--------|----------|
| GET | 获取资源 | 是 | 是 | 查询数据 |
| POST | 创建资源 | 否 | 否 | 提交表单、上传文件 |
| PUT | 全量替换资源 | 是 | 否 | 更新用户全部信息 |
| DELETE | 删除资源 | 是 | 否 | 删除记录 |
| PATCH | 部分更新资源 | 否 | 否 | 修改用户邮箱 |
| HEAD | 获取响应头（无响应体） | 是 | 是 | 检查资源是否存在 |
| OPTIONS | 查询服务器支持的方法 | 是 | 是 | CORS 预检请求 |

**幂等性**：多次执行同一请求，结果相同（GET、PUT、DELETE 幂等；POST 不幂等）。
**安全性**：不会修改服务器资源（GET、HEAD、OPTIONS 安全）。

**HTTP 状态码分类**：
- **1xx（信息性）**：请求已接收，继续处理。如 101 Switching Protocols（WebSocket 升级）。
- **2xx（成功）**：200 OK；201 Created（资源创建成功）；204 No Content（无响应体）。
- **3xx（重定向）**：301 永久重定向；302 临时重定向；304 Not Modified（缓存命中）。
- **4xx（客户端错误）**：400 Bad Request；401 Unauthorized；403 Forbidden；404 Not Found；405 Method Not Allowed；429 Too Many Requests（限流）。
- **5xx（服务端错误）**：500 Internal Server Error；502 Bad Gateway；503 Service Unavailable；504 Gateway Timeout。

### 考查要点

- GET 与 POST 的语义区别和适用场景
- PUT 与 PATCH 的差异（全量 vs 部分更新）
- 幂等性和安全性的概念区分
- 301 vs 302 重定向的区别与 SEO 影响
- 401 vs 403 的语义差异
- CORS 预检请求（OPTIONS）的作用
