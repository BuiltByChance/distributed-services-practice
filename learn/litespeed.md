# LiteSpeed Web Server 怎样把一个网站里的 /stock/ 交给后端

[专题首页](../README.md)　·　[从头学](README.md)　·　[配套实作](../practice/07-litespeed/README.md)　·　[独立练习](../practice/07-litespeed/README.md#try-c0106)

**第一次读代码**　[基础课](basics/README.md)　·　[术语和符号](basics/symbols.md)　·　[进程、日志、端口、磁盘与容器](basics/ops.md)　·　[配置文件、缩进、环境变量与占位符](basics/config.md)　·　[从本机地址到 HTTP 请求与 JSON 响应](basics/network.md)　·　[打开终端、进入目录、读命令、停止服务](basics/terminal.md)

**需要时回看**　[Web 服务器](web-server.md)　·　[反向代理](reverse-proxy.md)

你有一个练习站点，静态首页应该由站点本身提供，访问 /stock/1 却要转交给 Node 服务。LiteSpeed Web Server（LSWS）可以通过 WebAdmin 中的监听器、虚拟主机、外部应用和代理上下文表达这些关系。先把请求路径画清楚，才知道界面里每个值填在哪里。

本课按商业版 LiteSpeed Web Server 的原生虚拟主机设置说明。已在本机核对 Node 后端和验证脚本，未在商业版实例应用设置。没有这个环境时，依然能完成第一步，并在 NGINX 或 Caddy 章节观察同一类路径问题。使用面板管理的站点要遵循相应集成方式，不能把原生虚拟主机、面板规则或 OpenLiteSpeed 的界面直接混用。

## 先知道一个正确的后端应该长什么样

在 `practice/01-stock` 运行 `node stock.mjs 8411 A`。另开终端进入 `practice/07-litespeed`，执行 `python verify.py http://127.0.0.1:8411`。预期三行依次对应 1 号库存 2、2 号库存 0、9 号 404。先认出脚本里的三个细节。

- `base + "/stock/" + book` 拼出目标地址。base 只是入口地址部分，可将端口与业务路径分开观察。
- `except HTTPError as error` 接住非成功的 HTTP 结果。9 号要检查 404 和正文，不是只要程序抛错就算通过。
- `assert data["source"] == "A"` 证明在这个固定样本里真正回答的是 A。还会比对 id 与 left，防止入口返回固定成功页。

## 在 WebAdmin 里跟一遍四个决定

只在自己的隔离练习虚拟主机配置，事先保留当前设置，确认可以恢复。示例建议 LSWS 和 Node 在同一台测试主机、同一网络空间内运行。

| 你在回答什么 | 界面中的对应项 | 这个练习的值 |
| --- | --- | --- |
| 去哪个地址接连接 | Listener | 本机 127.0.0.1，HTTP 端口 8418 |
| 这个请求属于哪个站 | Virtual Host Mappings | 测试 Host 对应的练习虚拟主机 |
| 库存程序实际在哪里 | 该虚拟主机的 External App，类型 Web Server | 名字 StockLocal，地址 127.0.0.1:8411 |
| 哪些路径要交给它 | 该虚拟主机的 Context，类型 Proxy | URI /stock/，Web Server 选 StockLocal |

Listener 只说明接收入口。一个入口可以服务多个站点，所以还要用请求的 Host 与映射选中正确的虚拟主机。先在练习站点放一份能辨认的静态首页，通过 8418 确认到达的是这一站。External App 保存具体的后端目标，名称 StockLocal 用来被引用。这里地址字段写主机与端口。不要误填成浏览器访问的入口端口，否则甚至可能形成循环。

Context 在此处代表这个站点里匹配特定 URI 的一组处理设置。我们有意让外部和后端都使用 /stock/，省去额外的路径改写。按配套实作设置连接与超时，在独立练习环境保存并按当前管理方式应用配置。打开原静态页，再执行 `python verify.py http://127.0.0.1:8418`，与第一步比较。

## 分清哪一层出了问题

能直接请求 8411，却连不上 8418，先看监听地址与进程。看到另一个站点的首页，先看 Host 和虚拟主机映射。首页正常，只有 /stock/ 失败，查代理上下文、实际转发路径和外部应用地址。若入口与库存分别在两个容器里，127.0.0.1 往往指向各自容器，不能直接拿这里同一网络空间的假设套用。

<details>
<summary>自己设计验收　将后端换成 B，哪些结果应该变，哪些不应变化？</summary>

先在同机启动 `node stock.mjs 8412 B`，用 curl 直连 /stock/1 验证来源。副本里将 StockLocal 的后端地址切到 8412，入口仍为 8418。验证脚本的来源断言也要从 A 调为 B。保持路径、库存 2 与 0、未知书号 404 和静态首页都不变。再恢复 A 并核对。脚本原版只允许 8411 和 8418 作为入口，不会接受 8412 的直接检查。

</details>

[LSWS 监听设置](https://www.litespeedtech.com/docs/webserver/config/listener-general)　·　[外部 Web Server](https://www.litespeedtech.com/docs/webserver/config/extapps/webserver)　·　[Proxy Context](https://www.litespeedtech.com/docs/webserver/config/context/proxy)　·　[官方代理配置示例](https://docs.litespeedtech.com/lsws/cp/cpanel/rewrite-proxy/)

## 换个情况，自己判断

练习中直接访问后端能查库存，通过 LSWS 也能看到正确的静态首页，唯独 /stock/1 没有转给后端。优先核对哪里？

- **A**　检查 /stock/ 对应的代理上下文
- **B**　把库存服务的外部应用地址改成站点自己的入口端口
- **C**　把首页标题直接改成库存数字

<details>
<summary>选好了，再看每种说法的理由</summary>

**选 A。** 首页证明入口能够服务该站，后端直连也成功。还要把对应的路径和实际后端地址连接起来。

**如果你选了 B**　这样可能把请求又交回入口。外部应用应当指向真正提供库存的进程。

**如果你选了 C**　这只能改变静态文件显示的内容，不能验证请求能否到达库存程序。

</details>

---

**继续动手**　[LiteSpeed Web Server 给练习虚拟主机接入库存后端](../practice/07-litespeed/README.md)　·　[独立完成一道变式](../practice/07-litespeed/README.md#try-c0106)

**原始资料**　[docs.litespeedtech.com · 1](https://docs.litespeedtech.com/lsws/)　·　[docs.litespeedtech.com · 2](https://docs.litespeedtech.com/)

[← Caddy](caddy.md)　·　[专题目录](README.md)
