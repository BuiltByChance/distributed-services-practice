# Caddy 用两个 handle 分清静态文件和要转发的库存

[专题首页](../README.md)　·　[从头学](README.md)　·　[配套实作](../practice/06-caddy/README.md)　·　[独立练习](../practice/06-caddy/README.md#try-c0105)

**第一次读代码**　[基础课](basics/README.md)　·　[术语和符号](basics/symbols.md)　·　[进程、日志、端口、磁盘与容器](basics/ops.md)　·　[配置文件、缩进、环境变量与占位符](basics/config.md)　·　[从本机地址到 HTTP 请求与 JSON 响应](basics/network.md)　·　[打开终端、进入目录、读命令、停止服务](basics/terminal.md)

**需要时回看**　[反向代理](reverse-proxy.md)　·　[负载均衡](load-balancing.md)

现在想保持原有网站的地址结构。访问首页得到 HTML，访问 /api/stock/1 交给库存服务。Caddy 可以用 Caddyfile 这一种面向人的配置格式描述站点。先看一个只有固定文字的站点，再加入代理。全程只在本机使用 HTTP。

## 先看一次配置转换与校验

安装 Caddy 2，执行 `caddy version` 确认。进入 `practice/06-caddy` 的副本，先新建 `Firstfile`，保留原来的 Caddyfile。

```caddyfile
{
    admin off
    auto_https off
}

http://:8422 {
    bind 127.0.0.1
    respond /hello "hello"
    respond "missing" 404
}
```

第一对大括号放全局选项。此处关闭管理端点并明确关闭自动 HTTPS，避免本机练习涉及证书和管理接口。http://:8422 明确使用 HTTP 与该端口，bind 将实际监听限制在本机环回地址。respond 用于直接返回内容。/hello 为路径匹配器，另一条无路径限制的 respond 为其他请求返回 404。

```sh
caddy adapt --config Firstfile --adapter caddyfile --pretty
caddy validate --config Firstfile --adapter caddyfile
caddy run --config Firstfile --adapter caddyfile
```

--config 选择文件，--adapter 告诉工具按 Caddyfile 语法读取，即使文件叫 Firstfile 也能解析。adapt 将它转成内部配置使用的 JSON，--pretty 让缩进便于查看。validate 再检查模块加载和配置。run 保持在前台运行。访问 `http://127.0.0.1:8422/hello` 和 /other，看见 hello 与 missing。按 Ctrl+C 停止。

## 切到真实的两种工作

在 `practice/01-stock` 分别启动 `node stock.mjs 8411 A`、`node stock.mjs 8412 B`。回到 06-caddy，使用同样三条命令，将 Firstfile 换为项目已有的 Caddyfile。打开 8417 端口首页，点击查询，再单独打开 /not-there。看配置中两段相互配合的处理。

```caddyfile
handle_path /api/* {
    reverse_proxy 127.0.0.1:8411 127.0.0.1:8412 {
        lb_policy round_robin
        transport http {
            dial_timeout 1s
            response_header_timeout 2s
        }
    }
}
handle {
    root * ./public
    file_server
}
```

同一层级的这些 handle 分支互斥。先匹配 /api/ 开头的路径，handle_path 会把匹配的前缀 /api 去掉。reverse_proxy 于是把 /stock/1 送往一台库存服务。lb_policy 选择负载策略，这里明确设为 round_robin 轮询。dial_timeout 是建立连接的限制，response_header_timeout 是等待响应头的限制。

没有被前一条接手的请求进入 handle，root 指定静态资源目录。这里单独的星号表示匹配所有进入该分支的请求，file_server 才会实际读取文件并生成响应。访问 /not-there 时找不到静态文件，访问 /api/stock/9 时是后端明确返回未收录。用 curl -i 比较 X-Replica 与正文。

## 改动一个词，观察前缀

在副本里把 `handle_path /api/*` 暂时改成 `handle /api/*`。停止、validate、重新 run。浏览器请求 /api/stock/1 时，规则仍然匹配，但是普通 handle 保留 /api。库存没有这个入口，得到 404。恢复后又能读 2。这里关闭了 admin，靠当前终端 Ctrl+C 停止后重启，别对其他正在运行的服务操作。

Caddy 在满足条件的站点能自动管理 HTTPS，包含证书和跳转行为。此处为了专注路径选择，显式限定本机明文 HTTP，没有演练公网域名或证书申请。

<details>
<summary>独立题　同时支持 /inventory/stock/1，能直接把请求转向 /api/stock/1 吗？</summary>

可以更直接地在站点内复制整个 handle_path 分支，把第二份路径改成 `/inventory/*`。它会剥离 /inventory，库存仍接到 /stock/1。验证两条路径都返回 left 2，静态首页仍然存在。A、B 轮流响应时 source 可以不同，不要用整个 JSON 必须逐字相等作为条件。

</details>

[Caddyfile 的 handle_path](https://caddyserver.com/docs/caddyfile/directives/handle_path)　·　[反向代理](https://caddyserver.com/docs/caddyfile/directives/reverse_proxy)　·　[命令行](https://caddyserver.com/docs/command-line)

## 换个情况，自己判断

把 handle&#95;path /api/&#42; 改成 handle /api/&#42;，没有其他重写规则。后端现在收到的 /api/stock/2 会变成什么？

- **A**　/api/stock/2
- **B**　去掉前两段，剩下 /2
- **C**　去掉 /api，变为 /stock/2

<details>
<summary>选好了，再看每种说法的理由</summary>

**选 A。** handle 负责选中处理分支，原先随 handle&#95;path 自动发生的去前缀操作已取消。

**如果你选了 B**　匹配器里的星号允许匹配后续路径，不表示把路径删到只剩最后一段。

**如果你选了 C**　这是原先 handle&#95;path 去掉 /api 时的结果。只写 handle 没有这一步。

</details>

---

**继续动手**　[Caddy 用互斥的处理分支划分静态文件和 API](../practice/06-caddy/README.md)　·　[独立完成一道变式](../practice/06-caddy/README.md#try-c0105)

**原始资料**　[caddyserver.com](https://caddyserver.com/docs/automatic-https)

[← NGINX](nginx.md)　·　[专题目录](README.md)　·　[LiteSpeed Web Server →](litespeed.md)
