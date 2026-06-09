# 配置 DeepSeek

DeepSeek 用来做两件事：

- `ra llm "问题"`：直接问 DeepSeek。
- `ra ask --llm "问题"`：先检索本地资料，再让 DeepSeek 基于资料总结。

## 1. 配置文件在哪里

真实配置文件：

```text
/Users/xianghuaifeng/PycharmProjects/PythonProject2/.env
```

模板文件：

```text
/Users/xianghuaifeng/PycharmProjects/PythonProject2/.env.example
```

真实 API key 只能放 `.env`，不要放 `.env.example`。

## 2. 如何填写

打开：

```bash
cd /Users/xianghuaifeng/PycharmProjects/PythonProject2
open -a TextEdit .env
```

内容示例：

```text
DEEPSEEK_API_KEY=你的DeepSeek API Key
DEEPSEEK_MODEL=deepseek-chat
DEEPSEEK_BASE_URL=https://api.deepseek.com
DEEPSEEK_CA_BUNDLE=
```

规则：

- `=` 左右不要加空格。
- 不要加引号。
- 不要把 key 发到 GitHub。
- 如果 key 已经在聊天或公开位置暴露，去 DeepSeek 后台重置。

## 3. 测试 DeepSeek

```bash
ra llm "用一句话回答：你是否可以正常工作？"
```

成功时会返回文字。

## 4. 常见错误

### 缺少 DEEPSEEK_API_KEY

错误：

```text
缺少 DEEPSEEK_API_KEY。请在 shell 环境或本地 .env 中配置。
```

原因：

- `.env` 不存在。
- `.env` 里 `DEEPSEEK_API_KEY=` 后面是空的。
- 当前终端不在项目根目录运行。

检查：

```bash
pwd
ls -la .env
```

必须在：

```text
/Users/xianghuaifeng/PycharmProjects/PythonProject2
```

### SSL 证书错误

错误类似：

```text
CERTIFICATE_VERIFY_FAILED
self-signed certificate in certificate chain
```

先运行：

```bash
open "/Applications/Python 3.14/Install Certificates.command"
```

再测试：

```bash
ra llm "测试"
```

如果还失败，说明网络代理或安全软件可能注入了自签证书。需要把代理根证书导出成 PEM 文件，然后在 `.env` 中配置：

```text
DEEPSEEK_CA_BUNDLE=/absolute/path/to/proxy-root-ca.pem
```

### 网络 DNS 错误

错误类似：

```text
nodename nor servname provided, or not known
```

说明当前网络无法解析 DeepSeek 域名。换网络、开代理，或稍后重试。

## 5. 本地资料问答

先导入资料：

```bash
ra ingest text samples/test.txt
```

再问：

```bash
ra ask --llm "这份资料里的机会和风险是什么？"
```

注意：`ra ask --llm` 不是让模型凭空回答，而是先检索 `data/ibanker.db` 里的资料，再把片段交给 DeepSeek 总结。

