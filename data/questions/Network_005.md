---
category: 计算机网络
tags: [HTTPS, TLS, SSL, 加密, 安全]
difficulty: 中
---

## 请详细描述 HTTPS 中的 TLS 握手过程，以及 HTTPS 如何保证通信安全

HTTPS = HTTP + TLS/SSL，通过加密保证通信的安全性。请从 TLS 1.2 和 TLS 1.3 的区别出发，说明完整的密钥协商流程、证书验证机制，并解释 HTTPS 如何实现机密性、完整性和身份认证。

### 参考答案

**TLS 1.2 握手过程（四次往返，2-RTT）**：

1. **Client Hello**：客户端发送支持的 TLS 版本、密码套件列表、随机数（Client Random）。
2. **Server Hello**：服务器选定 TLS 版本和密码套件，发送随机数（Server Random）、数字证书（含公钥）。可选的 Server Key Exchange 用于 DH 等密钥交换算法。
3. **客户端验证证书**：验证证书链的合法性（CA 签名、有效期、域名匹配、吊销状态）。验证通过后生成 Pre-Master Secret，用服务器公钥加密发送给服务器。
4. **生成会话密钥**：双方通过 Client Random + Server Random + Pre-Master Secret 使用 PRF（伪随机函数）生成对称加密的会话密钥。
5. **Finished 报文**：双方发送 Finished 消息，使用会话密钥加密，验证握手完整性。

**TLS 1.3 改进（一次往返，1-RTT，支持 0-RTT）**：
- 仅支持前向安全的密钥交换算法（ECDHE），移除了 RSA 密钥交换。
- 将 Client Hello 后的密钥协商提前，服务器在 Server Hello 中直接携带密钥交换参数，减到 1-RTT。
- 支持 0-RTT 模式：使用之前会话的 PSK（Pre-Shared Key）恢复会话，Client Hello 中附带 PSK 后即可发送应用数据。

**HTTPS 安全三要素**：
- **机密性（Confidentiality）**：对称加密（如 AES-GCM）保护数据内容不被窃听。
- **完整性（Integrity）**：MAC（消息认证码）或 AEAD（认证加密）防止数据被篡改。
- **身份认证（Authentication）**：数字证书和 CA 信任链验证服务器身份，防止中间人攻击。

### 考查要点

- 对称加密与非对称加密在 HTTPS 中的分工
- 证书链验证和 CA 信任模型
- ECDHE 密钥交换的前向安全性原理
- TLS 1.2 与 TLS 1.3 的握手轮次差异
