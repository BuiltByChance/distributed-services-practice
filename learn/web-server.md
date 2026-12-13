# Web 服务器怎样从一个地址找到磁盘上的文件

[专题首页](../README.md)　·　[从头学](README.md)　·　[配套实作](../practice/05-nginx/README.md)　·　[独立练习](../practice/05-nginx/README.md#try-c0101)

**第一次读代码**　[基础课](basics/README.md)　·　[术语和符号](basics/symbols.md)　·　[进程、日志、端口、磁盘与容器](basics/ops.md)　·　[配置文件、缩进、环境变量与占位符](basics/config.md)　·　[从本机地址到 HTTP 请求与 JSON 响应](basics/network.md)　·　[打开终端、进入目录、读命令、停止服务](basics/terminal.md)

**需要时回看**　[HTTP](https://github.com/BuiltByChance/web-protocols-review/blob/main/learn/http.md)　·　[Node.js Web 框架](https://github.com/BuiltByChance/node-web-practice/blob/main/learn/node-web.md)

把 index.html 双击打开时，浏览器可以直接从磁盘读文件。把它放到 `http://127.0.0.1:8420/` 下面时，浏览器要先向一个正在运行的程序发出 HTTP 请求。这个接收请求并作出响应的程序就承担了 Web 服务器的工作。也有人用这个词指运行相关软件的整台机器，本课讨论软件。

## 亲手提供一张页面

进入 `practice/05-nginx` 的练习副本，先不启动 NGINX。打开其中的 public/index.html 看看标题和链接。用 Python 3 在 05-nginx 目录运行下列命令。这里仅分享指定的练习 public 目录，并且只在本机监听。

```sh
python -m http.server 8420 --bind 127.0.0.1 --directory public
```

`-m http.server` 运行 Python 自带的静态文件服务器模块。8420 是端口，--bind 选择监听地址，--directory 规定从哪个目录找文件。不要选一个含有私人资料的目录。打开 `http://127.0.0.1:8420/`。第一页出现「库存入口」。在另一个终端运行下面两条命令。PowerShell 下可以写 curl.exe。

```sh
curl -i http://127.0.0.1:8420/index.html
curl -i http://127.0.0.1:8420/not-there
```

第一份响应有 200、Content-Type 和 HTML 正文。第二个目标没有对应文件，返回 404。请求 / 时服务器按目录首页规则找到 index.html。给 public/index.html 的标题多加一个字符，保存，刷新或再次请求 /index.html，可以核对返回的正文已经变化。若浏览器还显示旧版，先在网络面板核对请求和缓存结果。

## 为什么页面能开，点击查询却失败

点击「查询库存」。这个链接的 href 是 /api/stock/1，浏览器仍然向同一个主机和 8420 端口发请求。刚才启动的程序只按目录提供静态内容，找不到对应文件，因此 404。浏览器并不知道另一个端口的 Node 程序能查库存。

现在进入 `practice/01-stock`，用一个新终端运行 `node stock.mjs 8411 A`。直接请求 `http://127.0.0.1:8411/stock/1` 会得到 JSON。这也是一个 HTTP 服务器，只是它用程序查询 Map 并动态产生数据。在 8420 再点链接仍然会失败。需要给一个统一入口明确规定，哪些地址查文件，哪些地址交给另一个服务。下一篇用反向代理完成。实验后在对应终端按 Ctrl+C 停止。

<details>
<summary>排错　打不开页面时，连接失败和 HTTP 404 分别证明了什么？</summary>

服务停止或端口写错时，浏览器可能根本建立不了连接。404 说明某个处理请求的服务器已经回答，只是目标未找到。先核对实际请求的主机、端口、路径，再看服务器终端的请求记录。若有反向代理，还要查是入口还是后面的服务给出的 404。

</details>

[Python 静态文件服务器](https://docs.python.org/3/library/http.server.html#command-line-interface)　·　[MDN 对 Web 服务器的说明](https://developer.mozilla.org/zh-CN/docs/Learn_web_development/Howto/Web_mechanics/What_is_a_web_server)

## 换个情况，自己判断

静态服务器把项目的 public 目录设为网站根目录，下面有 img/cover.png。应先试哪个请求路径？

- **A**　/public/img/cover.png
- **B**　/cover.png
- **C**　/img/cover.png

<details>
<summary>选好了，再看每种说法的理由</summary>

**选 C。** 网址中的根斜杠对应已经配置好的 public，从那里再走到 img 下的图片。

**如果你选了 A**　按本例映射，这相当于在 public 下面再找一层 public。

**如果你选了 B**　这个路径会在根目录直接找文件，省略了真实存在的 img 层。

</details>

---

**继续动手**　[NGINX 同时提供静态首页和双副本反向代理](../practice/05-nginx/README.md)　·　[独立完成一道变式](../practice/05-nginx/README.md#try-c0101)

**原始资料**　[MDN](https://developer.mozilla.org/en-US/docs/Learn_web_development/Howto/Web_mechanics/What_is_a_web_server)

[← 分布式配置中心](config-server.md)　·　[专题目录](README.md)　·　[反向代理 →](reverse-proxy.md)
