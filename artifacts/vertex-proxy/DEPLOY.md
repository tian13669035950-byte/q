# Vertex AI Proxy 部署说明

## 上传到 GitHub 时上传哪个目录

如果你新开一个 GitHub 仓库，推荐上传整个项目结构，至少要保持这个路径不变：

```text
artifacts/vertex-proxy/
```

不要把 `vertex-proxy` 里的文件全部打散放到仓库根目录，否则 Replit 的一键发布配置路径可能对不上。

最终可运行服务目录是：

```bash
artifacts/vertex-proxy
```

## 本目录必须包含的文件

```text
artifacts/vertex-proxy/
├── .replit-artifact/artifact.toml
├── deploy.sh
├── .env.example
├── requirements.txt
├── main.py
├── README.md
├── config/
├── proxy_manager/
├── src/
├── static/
└── bin/
```

## 本地运行命令

```bash
cd artifacts/vertex-proxy
bash deploy.sh
```

指定端口运行：

```bash
cd artifacts/vertex-proxy
PORT=8000 STRICT_PROXY=1 bash deploy.sh
```

## Replit 一键发布

发布配置已经写在：

```text
artifacts/vertex-proxy/.replit-artifact/artifact.toml
```

生产运行命令是：

```bash
bash artifacts/vertex-proxy/deploy.sh
```

健康检查路径：

```text
/health
```

## 强制 Token 获取规则

**获取 Token 必须走订阅链接里的代理节点。**

本项目默认：

```bash
STRICT_PROXY=1
```

这表示：

- Recaptcha Token 请求必须通过订阅节点启动的 `socks5://127.0.0.1:1080` 发出。
- Vertex 请求也必须走代理。
- 禁止使用 Racknerd/Replit 服务器直连 IP 获取 Token。
- 如果订阅节点不可用，服务会返回明确错误，不会自动切回直连。

默认订阅优先级：

1. `https://raw.githubusercontent.com/Barabama/FreeNodes/main/nodes/yudou66.txt`
2. 内置备用订阅链接

如果两个订阅都获取不到可用节点或 Token，服务会跳过直连，请到 `/proxy-manager` 或 `/admin` 添加新的订阅链接或自定义节点。

## 数据持久化

服务使用 SQLite 保存配置，默认数据库：

```text
config/vertex_proxy.db
```

持久化内容：

- 订阅链接
- 节点配置
- 当前激活节点
- 自定义节点
- 管理面板设置

服务重启后会继续读取数据库里的最新配置，不会恢复成默认值。