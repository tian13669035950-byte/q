# Vertex AI Proxy 部署说明

本仓库的代理服务位于 `artifacts/vertex-proxy/`。

## 一键部署

```bash
cd artifacts/vertex-proxy
cp .env.example .env
bash deploy.sh
```

`deploy.sh` 会自动加载 `.env`、安装依赖、初始化 SQLite 数据库，并启动代理服务。

## Token 获取方式

服务默认启用 `STRICT_PROXY=1`，Recaptcha Token 和 Vertex 请求都必须经过订阅节点代理，不会使用 Racknerd/Replit 直连 IP。

默认订阅顺序：

1. `https://raw.githubusercontent.com/Barabama/FreeNodes/main/nodes/yudou66.txt`
2. 内置备用订阅链接

如果两个订阅都无法提供可用节点或 Token 获取失败，服务会跳过直连并返回明确错误，等待用户在 `/proxy-manager` 或 `/admin` 中更新订阅/节点。

## 数据库配置

默认数据库为 SQLite：

```bash
CONFIG_DB_PATH=./config/vertex_proxy.db
```

数据库表包含：

- `subscription_urls`：订阅链接
- `node_configurations`：订阅节点配置
- `app_state`：当前活跃节点、自定义节点、设置等状态

网页每次加载订阅链接和节点时都会读取数据库中的最新数据；保存订阅、刷新节点、选择节点、自定义节点都会写回数据库，服务重启后不会恢复为默认值。

## 关键环境变量

| 变量 | 说明 |
|---|---|
| `PORT` | 服务端口，默认 `8000` |
| `STRICT_PROXY` | 默认 `1`，禁止直连获取 Token |
| `CONFIG_DB_PATH` | SQLite 数据库路径 |
| `ADMIN_PASSWORD` | 管理后台密码 |
| `API_KEY` | OpenAI 兼容接口密钥 |
| `SESSION_SECRET` | 管理后台 session 签名 |

## 验证

```bash
curl http://127.0.0.1:8000/health
curl http://127.0.0.1:8000/proxy-manager/sub-urls
curl http://127.0.0.1:8000/proxy-manager/list
```

重启服务后再次访问 `/proxy-manager/sub-urls` 和 `/proxy-manager/list`，应继续显示数据库中保存的订阅链接和节点配置。
