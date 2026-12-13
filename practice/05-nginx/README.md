# 05　NGINX 同时提供静态首页和双副本反向代理

[← 上一章](../04-config/README.md)　·　[从零学](../../learn/README.md)　·　[专题首页](../../README.md)　·　[按词找练习](../index.md)　·　[本章自测](../quiz.md#quiz-05)　·　[下一章 →](../06-caddy/README.md)

**验收目标**　让同一地址既能读文件也能查询库存，通过响应头和访问日志找出实际处理请求的实例。

**实测**　Linux、NGINX 1.24、两个 Node HTTP 服务。检查配置、静态 HTML、路径前缀、轮询和单副本故障

<details>
<summary>本章文件 · 2 份</summary>

- [nginx.conf](nginx.conf)
- [public/index.html](public/index.html)

</details>

<a id="learn-c0101"></a><a id="learn-c0102"></a><a id="learn-c0103"></a><a id="learn-c0104"></a>

**先读懂这一步**　[Web 服务器](../../learn/web-server.md)　·　[NGINX](../../learn/nginx.md)　·　[反向代理](../../learn/reverse-proxy.md)　·　[负载均衡](../../learn/load-balancing.md)

<details>
<summary>先修回顾与原始资料 · Web 服务器 / NGINX / 反向代理 / 负载均衡</summary>

**Web 服务器（Web Server）**　在网络上接收 HTTP 请求并返回响应的软件，也可指承载它的机器。既能直接提供静态文件，也能把动态请求交给其他程序。

[MDN](https://developer.mozilla.org/en-US/docs/Learn_web_development/Howto/Web_mechanics/What_is_a_web_server)　·　[独立练习](#try-c0101)

**NGINX（Nginx）**　主进程管理配置与工作进程，工作进程以事件驱动方式处理连接。HTTP 配置可按主机与路径选择文件服务、代理等行为。

[nginx.org](https://nginx.org/en/docs/beginners_guide.html)　·　[独立练习](#try-c0102)

**反向代理（Reverse Proxy）**　代理代表服务端接收外部请求，选定上游后转发，再把响应送回客户端。它可以统一处理 TLS、路由、缓冲与头部传递。

[nginx.org](https://nginx.org/en/docs/http/ngx_http_proxy_module.html#proxy_pass)　·　[独立练习](#try-c0103)

**负载均衡（Load Balancing）**　在多个可用实例之间分配流量。可按轮询、权重或活跃连接等选择上游，目的在于分担处理压力并容纳实例变化。

[nginx.org](https://nginx.org/en/docs/http/load_balancing.html)　·　[独立练习](#try-c0104)

</details>

先按 [第 1 章](../01-stock/README.md) 在同一台主机启动 `node stock.mjs 8411 A` 和 `node stock.mjs 8412 B`。先直连两个 /stock/1，确认响应的 X-Replica 不同。其余 Spring 服务与 Python 目录服务均可停止。

进入此章，使用已安装或独立解压的 NGINX。以下 Bash 命令使用当前目录作为单独的前缀，端口大于 1024，无需修改系统服务和主配置。Windows 下可从解压后的程序目录调用 nginx.exe，-p 传本章绝对目录并保留末尾斜线，先创建 logs 和 temp 文件夹。可在本章的 PowerShell 终端执行 `New-Item -ItemType Directory -Path logs,temp -Force`。在 Windows 解压版下若 -t 先报语法正确，随后提示无法创建 temp/client_body_temp，就先补齐这个上级目录。

```bash
mkdir -p logs
nginx -p "$PWD/" -c nginx.conf -t
nginx -p "$PWD/" -c nginx.conf
curl -i http://127.0.0.1:8416/
curl -i http://127.0.0.1:8416/api/stock/1
curl -i http://127.0.0.1:8416/api/stock/1
tail -n 5 logs/access.log
```

**[nginx.conf](nginx.conf)**

```nginx
worker_processes 1;
pid logs/nginx.pid;
error_log logs/error.log warn;
events { worker_connections 256; }
http {
  log_format route '$status $uri $upstream_addr $upstream_status $request_time';
  access_log logs/access.log route;

  upstream inventory {
    server 127.0.0.1:8411 max_fails=1 fail_timeout=5s;
    server 127.0.0.1:8412 max_fails=1 fail_timeout=5s;
  }
  server {
    listen 127.0.0.1:8416;
    server_name localhost;
    location = / {
      root public;
      index index.html;
    }
    location = /index.html {
      root public;
      default_type text/html;
    }
    location /api/ {
      proxy_set_header Host $host;
      proxy_connect_timeout 1s;
      proxy_read_timeout 2s;
      proxy_next_upstream error timeout;
      proxy_next_upstream_tries 2;
      proxy_pass http://inventory/;
    }
    location / { return 404; }
  }
}
```

## 读路径

访问根路径时先选择精确位置，index 处理器找到 [首页](public/index.html)，再由对应位置把文件作为 HTML 返回。此时上游相关日志字段通常是短横线。访问 /api/stock/1 时命中 /api/，proxy_pass 带有结尾的 /，因此在这个常规前缀 location 中把匹配部分替换为 /，后端实际收到 /stock/1。去掉 proxy_pass 后面的斜线通常会把 /api/ 一并传给后端。本例后端没有这个路径，结果是 404。

## 读负载分配与失败

上游组有两台等权服务器，默认轮询。连续多次请求，检查 X-Replica、正文 source 与日志 upstream_addr，健康时应该都能看到 A、B。单个入口有一个 worker 方便复习，真实多 worker、多连接状态下不能假设任意两次观察一定严格交替。

停止 B 后再请求几次。一次连接失败符合 error 条件时，允许在请求尚可重试的情况下转向其他节点，最多尝试两个节点。检查日志有没有同时记录两个地址。失败计数与 fail_timeout 让暂时失效的节点稍后再被尝试。恢复 B，等待约 6 秒后复查。注意 404 来自有效业务响应，本例不会因此自动把请求改发给另一台。写请求重试必须单独考虑副作用。

## 变更和停止

```bash
nginx -p "$PWD/" -c nginx.conf -t
nginx -p "$PWD/" -c nginx.conf -s reload
nginx -p "$PWD/" -c nginx.conf -s quit
```

仅对自己刚启动的实例操作，使用同一个前缀与 PID 文件。新配置先检查再重载。验证失败时恢复前一版文件再检查，保留原进程运行。

## 独立任务

把两台权重改为 A 2、B 1。先让两台健康，再用 12 次串行请求计数。为什么一两次观察不足以判断权重？

<details>
<summary>核对</summary>

给 A 对应 server 增加 weight=2。重新加载后连续统计，健康、等时、无失败的较长窗口通常接近 2 比 1。核对响应来源与日志，排除上游故障、重试和请求命中静态位置。权重近似控制请求选择比例，不保证两台算力使用量也按该比例分配。

</details>

[NGINX 入门](https://nginx.org/en/docs/beginners_guide.html) · [proxy_pass](https://nginx.org/en/docs/http/ngx_http_proxy_module.html#proxy_pass) · [上游组](https://nginx.org/en/docs/http/ngx_http_upstream_module.html) · [负载均衡](https://nginx.org/en/docs/http/load_balancing.html)

## 分项练习

先合上示例，完成下列改写或推演，再展开核对。每次保留一份能证明结果的记录，例如测试输出、前后对照或时序图。

<a id="try-c0101"></a>

### Web 服务器（Web Server）

同一端口同时提供首页和库存。用三个请求分辨静态返回、动态转发、未知路径。

<details>
<summary>核对做法与结果</summary>

检查根路径的 HTML、/api/stock/1 的 JSON、无匹配路径的 404。观察代理访问日志中哪些请求有上游地址。静态页可用只能证明入口进程和该文件可读。

[回看讲解](#learn-c0101)

</details>

<a id="try-c0102"></a>

### NGINX（Nginx）

在临时 NGINX 前缀目录中修改一个 location。怎样确保配置错误不会中断旧服务？

<details>
<summary>核对做法与结果</summary>

使用与启动时一致的前缀和配置参数执行 nginx -t。仅在通过后对这一个练习实例 reload。对照原路径、新路径和错误日志，检查相对 root 与 PID 文件指向。

[回看讲解](#learn-c0102)

</details>

<a id="try-c0103"></a>

### 反向代理（Reverse Proxy）

同一条 /api/stock/1 请求，分别使用末尾带斜线和不带斜线的 proxy_pass。

<details>
<summary>核对做法与结果</summary>

对照本例 location /api/。有 URI 部分的写法替换匹配前缀，后端收到 /stock/1。没有 URI 部分时原路径通常仍带 /api，检查后端路由为何给 404。

[回看讲解](#learn-c0103)

</details>

<a id="try-c0104"></a>

### 负载均衡（Load Balancing）

两个库存实例同时运行，连续请求六次。停止一个再读，解释某一次响应为什么可能有两个上游地址。

<details>
<summary>核对做法与结果</summary>

记录 X-Replica、upstream_addr 与 upstream_status。健康时应能看到两种来源。连接错误或超时可以按本例重试另一个实例，地址序列反映一次请求的多次尝试。写操作另评估重复风险。

[回看讲解](#learn-c0104)

</details>

---

[← 上一章](../04-config/README.md)　·　[从零学](../../learn/README.md)　·　[专题首页](../../README.md)　·　[按词找练习](../index.md)　·　[本章自测](../quiz.md#quiz-05)　·　[下一章 →](../06-caddy/README.md)
