---
category: 计算机网络
tags: [WebSocket, 全双工通信, 实时通信, 应用层]
difficulty: 难
---

## 请详细解释 WebSocket 协议的工作原理，包括握手升级、数据帧格式、心跳机制，以及与 HTTP 长轮询的对比

WebSocket 是实现实时双向通信的关键协议，广泛应用于在线聊天、实时推送、协同编辑等场景。请从协议升级握手开始，说明 WebSocket 如何在 HTTP 基础上建立全双工连接，解释其数据帧格式，并对比 WebSocket 与 HTTP 长轮询（Long Polling）、Server-Sent Events（SSE）的优劣。

### 参考答案

**WebSocket 握手升级**：

WebSocket 连接通过 HTTP Upgrade 机制建立。客户端发送一个特殊的 HTTP 请求：
```
GET /chat HTTP/1.1
Host: server.example.com
Upgrade: websocket
Connection: Upgrade
Sec-WebSocket-Key: dGhlIHNhbXBsZSBub25jZQ==
Sec-WebSocket-Version: 13
```

服务器验证后返回 101 Switching Protocols：
```
HTTP/1.1 101 Switching Protocols
Upgrade: websocket
Connection: Upgrade
Sec-WebSocket-Accept: s3pPLMBiTxaQ9kYGzzhZRbK+xOo=
```
- `Sec-WebSocket-Accept` 是对客户端 `Sec-WebSocket-Key` 拼接 GUID `258EAFA5-E914-47DA-95CA-C5AB0DC85B11` 后做 SHA-1 再 Base64 编码，用于验证握手完整性，防止意外的 WebSocket 连接。

**数据帧格式**：
- FIN（1 bit）：是否最后一帧。
- Opcode（4 bits）：帧类型（0x1=文本、0x2=二进制、0x8=关闭、0x9=Ping、0xA=Pong）。
- MASK（1 bit）：客户端到服务器的帧必须掩码，防止缓存投毒攻击。
- Payload Length（7/7+16/7+64 bits）：负载长度，支持 0-125、126（2 字节）、127（8 字节）。
- Masking Key（4 bytes）：掩码密钥，客户端对负载做异或运算。
- Payload Data：实际传输的应用数据。

**心跳机制（Ping/Pong）**：
- 发送方通过 Ping 帧（Opcode=0x9）探测对方是否在线。
- 接收方回复 Pong 帧（Opcode=0xA）。
- 如果一段时间未收到 Pong，判定连接断开，触发重连。

**WebSocket vs HTTP 长轮询 vs SSE**：

| 特性 | WebSocket | HTTP 长轮询 | SSE |
|------|-----------|------------|-----|
| 通信方向 | 全双工 | 半双工（客户端发起） | 单向（服务器→客户端） |
| 协议开销 | 帧头 2-10 字节 | 每次请求完整 HTTP 头 | 基于 HTTP，头部开销小 |
| 连接数 | 1 个 TCP 连接 | 反复创建/释放连接 | 1 个长连接 |
| 二进制支持 | 原生支持 | 需编码 | 仅文本 |
| 自动重连 | 需自行实现 | 天然恢复 | 浏览器内置重连 |
| 适用场景 | 实时对话、游戏 | 兼容性好的实时通知 | 消息推送、股票行情 |

### 考查要点

- HTTP Upgrade 握手的过程和 Sec-WebSocket-Key/Accept 的计算
- 为什么客户端需要掩码（防止中间代理缓存投毒）
- WebSocket 帧的 Opcode 类型及其用途
- WebSocket 与 SSE 的应用场景选择
- 断线重连和心跳保活的工程实现
