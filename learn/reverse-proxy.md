# 反向代理为什么可以让浏览器访问 8416，实际查书的却是 8411

[专题首页](../README.md)　·　[从头学](README.md)　·　[配套实作](../practice/05-nginx/README.md)　·　[独立练习](../practice/05-nginx/README.md#try-c0103)

**第一次读代码**　[基础课](basics/README.md)　·　[术语和符号](basics/symbols.md)　·　[进程、日志、端口、磁盘与容器](basics/ops.md)　·　[配置文件、缩进、环境变量与占位符](basics/config.md)　·　[从本机地址到 HTTP 请求与 JSON 响应](basics/network.md)　·　[打开终端、进入目录、读命令、停止服务](basics/terminal.md)

**需要时回看**　[Web 服务器](web-server.md)　·　[API 网关](api-gateway.md)

网页链接指向 `/api/stock/1`，库存程序只认识 `/stock/1`，还在另一个端口。可以让一个服务器接收浏览器请求，自己再去访问库存程序，拿到结果后回复浏览器。这种从服务一侧接手请求并转交后端的方式叫反向代理。浏览器只需要知道入口的公开地址。

## 先在纸上把两段连接分开

```text
浏览器          GET /api/stock/1         入口服务器
  │ ─────────────────────────────────→ 127.0.0.1:8416
  │                                        │
  │                                        │ GET /stock/1
  │                                        ↓
  │                                   127.0.0.1:8411
  │                                        │ 200 + JSON
  │ ←──────────────────────────────────────┘
```

图中入口会在另一段连接上扮演客户端。入口后面的库存服务器在配置里常称 upstream，即上游。入口可以改写路径、选择目标、添加响应头。**重定向**则是告诉浏览器改去另一个地址，浏览器需要自己再发请求。这里正常访问没有要求浏览器去打开 8411，地址栏仍是 8416。

## 最小对照，三次请求定位路径改写

先按配套 `practice/05-nginx` 启动 A、B 两个库存与 NGINX。第一次接触 NGINX，可以先打开后面的 NGINX 讲解按启动部分操作，再回到这里。用终端运行以下三条，只动主机后面的端口和路径。

```sh
curl -i http://127.0.0.1:8411/stock/1
curl -i http://127.0.0.1:8411/api/stock/1
curl -i http://127.0.0.1:8416/api/stock/1
```

第一条成功，第二条应为 404，第三条又成功。前两条证明库存本身不认识 api 这一段。第三条能成功，说明入口把它正确处理了。搜索 nginx.conf，找到对应的两行核心设置。下面省略了项目里的超时等选项。

```nginx
location /api/ {
    proxy_pass http://inventory/;
}
```

location 指出匹配 /api/ 开头的地址。inventory 是配置文件里的一组上游，能选到 A 或 B。这里的 proxy_pass 在主机名后**带了一个斜线**，它是要替换进去的 URI 路径 /。针对本例这种普通前缀规则，将 /api/ 替换为 /，保留剩余 stock/1，于是得到 /stock/1。

停掉自己刚才启动的练习进程。在个人副本把 `http://inventory/` 改成 `http://inventory`，保留分号。检查配置并重新启动。现在没有指定要替换进去的路径，在这份简单配置中，上游会收到 /api/stock/1 并返回 404。恢复斜线并再次验证。涉及正则位置、变量和另外的 rewrite 指令时，路径规则会更复杂，不能把这个演示概括成「所有代理都应加斜线」。

## 看响应头与日志判断是否经过后端

浏览器地址只显示入口。curl -i 返回的 X-Replica 是库存程序带来的标志。再打开 logs/access.log 的最后几行，查 /api/stock/1 对应的实际目标端口和 upstream_status。访问 /index.html 时，页面直接从本地文件返回，上游字段通常是短横线。入口程序能同时做静态文件和代理两种工作。

<details>
<summary>自己判断　将后端改到 8421，只改 HTML 中的相对链接能修好吗？</summary>

如果入口地址和对外路径不变，只需调整实际目标清单并验证转发，再核对新目标能直接访问。HTML 仍用 /api/stock/1。若让网页直接访问一个内部端口，就改变了浏览器所连的入口，还可能引入新的跨源问题。先区分要改的是外部接口还是内部地址。

</details>

[NGINX 如何向后端传递请求](https://nginx.org/en/docs/http/ngx_http_proxy_module.html#proxy_pass)　·　[反向代理说明](https://nginx.org/en/docs/beginners_guide.html#proxy)

## 换个情况，自己判断

浏览器请求本机 8416 的 /api/stock/1，库存程序却记录自己在 8411 收到 /stock/1。为什么地址栏没有变？

- **A**　浏览器肯定收到了重定向并把地址改了又改回来
- **B**　端口号和路径在 HTTP 请求里都不起作用
- **C**　代理自己向后端发第二次请求并把结果交给浏览器

<details>
<summary>选好了，再看每种说法的理由</summary>

**选 C。** 一个地址给浏览器用，另一个地址由代理在服务侧使用。本例的路径改写也发生在代理一侧。

**如果你选了 A**　这里无需让浏览器另发请求。可以在网络面板核对有没有重定向响应。

**如果你选了 B**　监听端口和映射路径会决定请求落到哪个程序、哪条规则。

</details>

---

**继续动手**　[NGINX 同时提供静态首页和双副本反向代理](../practice/05-nginx/README.md)　·　[独立完成一道变式](../practice/05-nginx/README.md#try-c0103)

**原始资料**　[nginx.org](https://nginx.org/en/docs/http/ngx_http_proxy_module.html#proxy_pass)

[← Web 服务器](web-server.md)　·　[专题目录](README.md)　·　[负载均衡 →](load-balancing.md)
