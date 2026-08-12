---
category: 计算机网络
tags: [REST, API设计, HTTP, 接口规范]
difficulty: 中
---

## 什么是 RESTful API？请结合 Richardson 成熟度模型，说明设计一个好的 REST API 应遵循哪些原则

REST（Representational State Transfer）是目前最主流的 API 设计风格。请从资源导向、无状态、统一接口等核心原则出发，结合 Richardson Maturity Model 的四个层级，说明 RESTful API 的设计要点，并给出实际的 URL 设计、HTTP 方法使用、状态码选择和版本管理的最佳实践。

### 参考答案

**REST 核心原则**：

1. **资源导向（Resource-Oriented）**：一切皆资源，用 URL 唯一标识。例如 `/users/123` 表示 ID 为 123 的用户。
2. **统一接口（Uniform Interface）**：使用标准 HTTP 方法操作资源——GET（查询）、POST（创建）、PUT（全量更新）、PATCH（部分更新）、DELETE（删除）。
3. **无状态（Stateless）**：每个请求包含所有必要信息，服务器不保存客户端会话状态。认证信息通过 Authorization 头传递（如 JWT Token）。
4. **表现层状态转换**：客户端通过资源的表现（JSON/XML）来改变服务器状态。
5. **HATEOAS**（Hypermedia as the Engine of Application State）：响应中包含可用的下一步操作链接，使 API 具有自描述性。

**Richardson 成熟度模型（Richardson Maturity Model）**：

| 层级 | 名称 | 描述 | 示例 |
|------|------|------|------|
| L0 | 使用 HTTP 作为传输 | 所有请求发到同一 URL，用 SOAP/RPC | POST `/api` + XML body |
| L1 | 资源划分 | 不同资源用不同 URL | `/users`, `/orders` |
| L2 | HTTP 动词 | 使用正确方法 + 状态码 | `GET /users/1`, `DELETE /users/1`, 返回 201/404 等 |
| L3 | HATEOAS | 响应含超媒体链接 | `{"links": [{"rel":"self", "href":"/users/1"}]}` |

大多数生产环境的 REST API 达到 L2 级别。L3（HATEOAS）在传统 JSON API 中使用较少，但在 HAL、JSON-LD 等格式中有应用。

**REST API 设计最佳实践**：

- **URL 命名**：使用名词复数（`/users` 而非 `/getUsers`），层级表达关系（`/users/123/orders`）。
- **过滤与分页**：使用查询参数 `GET /users?page=2&per_page=20&sort=created_at`。
- **状态码**：精确映射语义（201 创建成功、204 删除成功、400 参数错误、401 未认证、403 无权限、404 资源不存在、409 资源冲突）。
- **版本管理**：三种主流方式——URL 路径（`/v1/users`）、请求头（`Accept: application/vnd.api.v1+json`）、查询参数（`/users?version=1`）。推荐 URL 路径方式，简单直观。
- **错误响应格式**：统一错误体结构，包含错误码、消息、详细信息：
  ```json
  {
    "error": {
      "code": "INVALID_PARAMETER",
      "message": "email 格式不正确",
      "details": [{"field": "email", "reason": "invalid_format"}]
    }
  }
  ```
- **安全**：全站 HTTPS、身份认证 JWT/OAuth 2.0、限流（Rate Limiting）、输入校验。

### 考查要点

- REST 的六大约束（客户端-服务器、无状态、可缓存、统一接口、分层系统、按需代码）
- Richardson 成熟度模型的四个层级
- RESTful URL 设计的命名规范
- REST 与 GraphQL、gRPC 的对比和适用场景
- API 版本管理的策略选择
- 统一错误响应格式的设计
