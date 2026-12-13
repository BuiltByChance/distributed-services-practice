# 06　Caddy 用互斥的处理分支划分静态文件和 API

[← 上一章](../05-nginx/README.md)　·　[从零学](../../learn/README.md)　·　[专题首页](../../README.md)　·　[按词找练习](../index.md)　·　[本章自测](../quiz.md#quiz-06)　·　[下一章 →](../07-litespeed/README.md)

**验收目标**　能把同一份路径契约改写成 Caddyfile，解释 handle_path 的前缀剥离和负载策略。

**实测**　Caddy 2.6 和两个本机库存实例。配置转换与校验，核对静态页、反向代理路径、来源和 404

<details>
<summary>本章文件 · 2 份</summary>

- [Caddyfile](Caddyfile)
- [public/index.html](public/index.html)

</details>

<a id="learn-c0105"></a>

**先读懂这一步**　[Caddy](../../learn/caddy.md)

<details>
<summary>先修回顾与原始资料 · Caddy</summary>

**Caddy**　支持自动 HTTPS 的 Web 服务器。为符合条件的站点管理证书和续期，并通常建立从 HTTP 到 HTTPS 的重定向。

[caddyserver.com](https://caddyserver.com/docs/automatic-https)　·　[独立练习](#try-c0105)

</details>

启动第 1 章的两个库存副本。进入本目录，执行下列命令。若浏览器曾保存其他站点的跳转，请直接使用给定的 http 地址。

```sh
caddy adapt --config Caddyfile --adapter caddyfile --pretty
caddy validate --config Caddyfile --adapter caddyfile
caddy run --config Caddyfile --adapter caddyfile
```

**[Caddyfile](Caddyfile)**

```
{
	admin off
	auto_https off
}

http://:8417 {
	bind 127.0.0.1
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
}
```

adapt 可以查看 Caddyfile 转成的 JSON 结构，validate 还会加载和校验模块。启动后访问 `http://127.0.0.1:8417/`，应返回 [静态页面](public/index.html)。/api/stock/1 应从上游返回 JSON。连续请求数次，记录来源。/not-there 和 /api/stock/9 都可能返回 404，前者来自文件处理，后者由库存服务生成。

## 三个必须理解的决定

1. 本地练习仅绑定环回地址，明确用 HTTP，关闭管理端点，停止用当前终端 Ctrl+C。Caddy 在满足条件的真实主机名环境中能自动处理 HTTPS，此处不会验证公网 DNS、证书颁发或续期。
2. handle_path 匹配后去掉 /api，转发到 /stock/1。后面的无条件 handle 收集其他路径。把第一段换成普通 handle 会保留 /api，因此后端可能 404。
3. 显式指定 round_robin，避免把默认策略误判成严格轮询。dial_timeout 管建立连接，response_header_timeout 管等首部，两者都不等于全链路请求上限。真实系统还需明确重试与健康检查。

## 动手改

将 /inventory/stock/1 也映射到同一个上游，保留老路径。先写两条验证，再重构配置。

<details>
<summary>验证</summary>

另加一个 handle_path /inventory/* 分支，复用同一组 reverse_proxy 目标，可用 snippet 与 import 减少重复。运行 validate。因本例关闭了 admin，停止本机练习进程后重启，再对两条地址比较正文与 X-Replica。静态根目录仍必须可访问，未知文件不能被转成库存请求。

</details>

[Caddy 命令](https://caddyserver.com/docs/command-line) · [handle_path](https://caddyserver.com/docs/caddyfile/directives/handle_path) · [reverse_proxy](https://caddyserver.com/docs/caddyfile/directives/reverse_proxy) · [自动 HTTPS](https://caddyserver.com/docs/automatic-https)

## 分项练习

先合上示例，完成下列改写或推演，再展开核对。每次保留一份能证明结果的记录，例如测试输出、前后对照或时序图。

<a id="try-c0105"></a>

### Caddy

将 Caddyfile 的 handle_path 换成 handle 后重试库存查询。

<details>
<summary>核对做法与结果</summary>

前者在匹配后剥离 /api，后者保留。核对源站实际路径，必要时显式改写。检查静态兜底和 round_robin 的效果。本机配置明确关闭自动 HTTPS，不能用这次结果证明公网证书已配置。

[回看讲解](#learn-c0105)

</details>

---

[← 上一章](../05-nginx/README.md)　·　[从零学](../../learn/README.md)　·　[专题首页](../../README.md)　·　[按词找练习](../index.md)　·　[本章自测](../quiz.md#quiz-06)　·　[下一章 →](../07-litespeed/README.md)
