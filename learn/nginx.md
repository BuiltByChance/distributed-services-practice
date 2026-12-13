# NGINX 从只回一句话，做到同一端口既能打开网页又能查库存

[专题首页](../README.md)　·　[从头学](README.md)　·　[配套实作](../practice/05-nginx/README.md)　·　[独立练习](../practice/05-nginx/README.md#try-c0102)

**第一次读代码**　[基础课](basics/README.md)　·　[术语和符号](basics/symbols.md)　·　[进程、日志、端口、磁盘与容器](basics/ops.md)　·　[配置文件、缩进、环境变量与占位符](basics/config.md)　·　[从本机地址到 HTTP 请求与 JSON 响应](basics/network.md)　·　[打开终端、进入目录、读命令、停止服务](basics/terminal.md)

**需要时回看**　[Web 服务器](web-server.md)　·　[反向代理](reverse-proxy.md)　·　[负载均衡](load-balancing.md)

NGINX 是可以接收 HTTP 请求、提供静态文件、代理到后端并做负载分配的服务器程序。先用一份十几行的配置，在自己的电脑打开一个固定地址。接着换成配套项目，逐段看为什么同一台服务器能把两种请求送往不同地方。

## 先在独立目录接一次请求

准备 NGINX 程序。Linux 或 macOS 终端执行 `nginx -v`，Windows 使用解压版 nginx.exe，确认能够找到该程序。本例在普通用户可写的练习目录运行，避免编辑系统服务的配置。若已有 NGINX 正在运行，尤其要保留下面各条命令相同的 -p 与 -c 设置和练习专用的 PID 路径。

进入 `practice/05-nginx` 的全新副本。保留原有 nginx.conf，新建 `first.conf`。本地示例使用空闲的 8421 端口。

```nginx
worker_processes 1;
pid logs/first.pid;
error_log logs/first-error.log warn;

events {
    worker_connections 128;
}

http {
    access_log logs/first-access.log;
    server {
        listen 127.0.0.1:8421;
        location = /hello {
            default_type text/plain;
            return 200 "hello\n";
        }
        location / {
            return 404;
        }
    }
}
```

在 Bash 执行下面几行。最后一条用于结束这次实验，只在看过响应后执行。

```bash
mkdir -p logs
nginx -p "$PWD/" -c first.conf -t
nginx -p "$PWD/" -c first.conf
curl -i http://127.0.0.1:8421/hello
curl -i http://127.0.0.1:8421/other
nginx -p "$PWD/" -c first.conf -s quit
```

PowerShell 中可以使用下面这组。这里假设 nginx.exe 在 PATH 中，若不在，将第二行右侧改成实际解压目录中 nginx.exe 的完整路径字符串。运行时保持当前所在目录为练习目录。

```powershell
New-Item -ItemType Directory -Path logs,temp -Force
$nginxProgram = (Get-Command nginx.exe).Source
$prefix = (Get-Location).Path.Replace('\', '/') + '/'
& $nginxProgram -p $prefix -c first.conf -t
& $nginxProgram -p $prefix -c first.conf
curl.exe -i http://127.0.0.1:8421/hello
curl.exe -i http://127.0.0.1:8421/other
& $nginxProgram -p $prefix -c first.conf -s quit
```

-p 设定路径前缀，带末尾斜线。-c 选择配置，-t 先检查语法和相关文件能否打开。只有检查成功才执行启动命令。-s quit 通知本练习配置指向的实例平稳退出。PowerShell 的 & 表示执行后面变量所指向的程序。Windows 解压版还要有 temp 目录。若看到 syntax is ok 后紧接着又出现 CreateDirectory 和 client_body_temp 错误，说明语法通过，但当前前缀下缺少临时目录。先补齐 logs 与 temp 再用 -t 检查。

## 按作用范围读配置

分号结束一条简单指令。大括号形成一个配置区块，里面的指令作用于相应范围。worker_processes 指工作进程数量。pid 文件记录用于管理本次实例的进程号。error_log 记录运行问题，access_log 记录访问。events 里的 worker_connections 限制每个工作进程能同时打开的连接数，代理时还要算连接上游的那一边。

http 包含 HTTP 处理的配置。server 指定一组站点规则。listen 指定接收连接的地址。`location = /hello` 的等号表示精确匹配，`/hello/` 多了斜线就不再相同。return 决定状态与响应内容。另一个 location / 在这里收下其余路径。因此 /hello 是 200 和 hello，/other 是 404。想验证配置变更，改成 `"hello again\n"`，重新检查并运行自己的实例。

## 切换到完整的双实例入口

先确认 first.conf 的实验已停止。分别在两个终端进入 `practice/01-stock`，执行 `node stock.mjs 8411 A` 和 `node stock.mjs 8412 B`。回到 05-nginx，沿用自己的命令格式，将配置名改为 nginx.conf。先 -t 再启动，地址端口换成 8416。暂时不要执行 quit。

打开 `http://127.0.0.1:8416/`。配套文件中 `location = /` 用 root public 指向静态文件目录。index 指定首页名，内部再找到 /index.html 对应的处理。点击链接，浏览器请求 /api/stock/1。这次是下面两处一起工作。

```nginx
upstream inventory {
    server 127.0.0.1:8411 max_fails=1 fail_timeout=5s;
    server 127.0.0.1:8412 max_fails=1 fail_timeout=5s;
}
```

upstream 给一组候选目标命名为 inventory。这里内部的 server 指一台后端，并非前面监听请求的 server 块。另一个位置 `location /api/` 中的 `proxy_pass http://inventory/;` 让 NGINX 从候选中选择一个，把改写后的 /stock/1 交给它。前面两篇的斜线实验与 12 次轮询都可以在这里做。

## 遇到失败先读哪一条日志

在 Bash 用 `tail -n 6 logs/access.log`，PowerShell 用 `Get-Content -Tail 6 logs/access.log`。配套 log_format 记录最终状态、请求路径、实际上游地址、上游状态与请求耗时。依次看首页、库存、未知书号、未知页面。404 且上游为短横线与 404 且有上游地址的来源不同。

proxy_connect_timeout 控制建立后端连接的时间，proxy_read_timeout 控制两次从上游读取数据之间允许的等待，不等于整个响应的总时间。max_fails 和 fail_timeout 影响何时暂时避开失败节点。proxy_next_upstream 和 tries 则决定本次请求在特定失败条件下是否以及最多尝试几个目标。这里演示只读 GET，不应照搬为可能产生重复写入的操作。

完成后使用 `nginx -p "$PWD/" -c nginx.conf -s quit`，或 PowerShell 的 `& $nginxProgram -p $prefix -c nginx.conf -s quit`，停止独立实例。确认指向练习路径。库存服务也可在各自终端 Ctrl+C。

<details>
<summary>练习　只给 /ready 返回 ready，不能让 /ready/extra 也命中</summary>

在 first.conf 的 server 区块中增加 `location = /ready { default_type text/plain; return 200 "ready\n"; }`。重新检查并启动。验证 /ready 为 200，/ready/extra 为 404，原有 /hello 仍正常。若写成普通前缀匹配，可能连更长路径一起处理。用完停止该练习实例。

</details>

[NGINX 入门](https://nginx.org/en/docs/beginners_guide.html)　·　[命令行选项](https://nginx.org/en/docs/switches.html)　·　[Windows 说明](https://nginx.org/en/docs/windows.html)　·　[代理指令](https://nginx.org/en/docs/http/ngx_http_proxy_module.html)

## 换个情况，自己判断

NGINX 练习只有 location = /hello 和兜底的 location /。依次请求 /hello、/hello/，哪几次命中第一条？

- **A**　都不命中，因为等号也必须出现在网址里
- **B**　只有第一次，/hello 要求精确匹配
- **C**　两次都命中，因为开头相同

<details>
<summary>选好了，再看每种说法的理由</summary>

**选 B。** 等号要求路径精确匹配，后者多了一个斜线字符，会交给本例中的兜底规则。

**如果你选了 A**　等号是配置里声明匹配方式的符号，不属于网址路径。

**如果你选了 C**　这里写了精确匹配。仅检查开头会把更长的路径也算进去。

</details>

---

**继续动手**　[NGINX 同时提供静态首页和双副本反向代理](../practice/05-nginx/README.md)　·　[独立完成一道变式](../practice/05-nginx/README.md#try-c0102)

**原始资料**　[nginx.org](https://nginx.org/en/docs/beginners_guide.html)

[← 负载均衡](load-balancing.md)　·　[专题目录](README.md)　·　[Caddy →](caddy.md)
