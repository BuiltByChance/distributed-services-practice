# 07　LiteSpeed Web Server 给练习虚拟主机接入库存后端

[← 上一章](../06-caddy/README.md)　·　[从零学](../../learn/README.md)　·　[专题首页](../../README.md)　·　[按词找练习](../index.md)　·　[本章自测](../quiz.md#quiz-07)

**验收目标**　区分监听器、虚拟主机、外部应用和代理上下文，能用入口与后端的响应差异定位问题。

**部分实测**　核对官方 WebAdmin 设置，并实测脚本对本地 Node 上游的 200、0 库存与 404。未操作商业版 LSWS 实例

<details>
<summary>本章文件 · 1 份</summary>

- [verify.py](verify.py)

</details>

<a id="learn-c0106"></a>

**先读懂这一步**　[LiteSpeed Web Server](../../learn/litespeed.md)

<details>
<summary>先修回顾与原始资料 · LiteSpeed Web Server</summary>

**LiteSpeed Web Server**　面向网站托管的 Web 服务器，商业版提供与 Apache 配置兼容的能力，可配合 PHP 处理器、控制面板和页面缓存工作。

[docs.litespeedtech.com · 1](https://docs.litespeedtech.com/lsws/)　·　[docs.litespeedtech.com · 2](https://docs.litespeedtech.com/)　·　[独立练习](#try-c0106)

</details>

需要已有、获授权的 **LiteSpeed Web Server** 隔离练习环境及 WebAdmin 权限。以原生虚拟主机方式为例。使用控制面板托管的实例可能由面板维护配置，应按对应集成说明操作。没有商业版环境也能完成上游检查，并能用前两章练习类似的路径与代理概念。

## 先证明源服务正常

在 LSWS 所在的同一测试主机，进入第 1 章运行 `node stock.mjs 8411 A`。回到本章，执行 `python verify.py http://127.0.0.1:8411`。第一行库存 2，第二行库存 0，最后一行 404。脚本固定本章两个本机入口，避免误测其他系统。

**[verify.py](verify.py)**

```python
import json, sys
from urllib.error import HTTPError
from urllib.request import urlopen
base = sys.argv[1].rstrip("/") if len(sys.argv) == 2 else "http://127.0.0.1:8418"
if base not in ("http://127.0.0.1:8411", "http://127.0.0.1:8418"):
    raise SystemExit("Use one of the two local demo listeners")
for book, code, left in [("1", 200, 2), ("2", 200, 0), ("9", 404, None)]:
    try:
        response = urlopen(base + "/stock/" + book, timeout=4)
    except HTTPError as error:
        response = error
    with response:
        data = json.load(response)
        assert response.status == code, (book, response.status)
        if code == 200:
            assert data["id"] == book and data["left"] == left
            assert data["source"] == "A"
        else:
            assert data["error"] == "missing"
        print(book, response.status, data)
```

## 将四个设置串起来

1. **Listener**　选择仅本机的独立 HTTP 监听器 127.0.0.1:8418。检查它的 Virtual Host Mappings 包含用于本实验的虚拟主机，域名匹配测试请求的 Host，例如 127.0.0.1。先放一个独有页面验证自己到达了正确站点，保存现有配置以便恢复。
2. **Virtual Host**　在 WebAdmin 的 Configuration → Virtual Hosts 选择刚才的练习站点。仅在此虚拟主机范围配置，避免影响其他站点。
3. **External App**　在该虚拟主机的 External App 页新增类型 Web Server。名称填 StockLocal，Address 填 `127.0.0.1:8411`，不带协议和路径。给这个低流量实验设置有限的 Max Connections，例如 4。Initial Request Timeout 和 Retry Timeout 可先各取 3 秒，再按官方界面和实际负载核对。记录修改前后的值。
4. **Context**　同一虚拟主机的 Context 页新增 Proxy，URI 设 `/stock/`，Web Server 选 StockLocal。这里后端本身就有同名 /stock/，无需沿用上一章剥掉 /api 的规则。保存并对**独立测试实例**做 Graceful Restart，使修改生效。

现在运行 `python verify.py http://127.0.0.1:8418`。对照两份输出，确认 200、库存数字、来源 A 和未命中的 404 全部一致。再访问事先准备的静态页，排除整个站点被误转发。保留一份干净配置用于还原，结束后撤销本次新增的映射和代理项，再次验证原有站点。

## 出现问题时先比较哪一段

- 端口无响应，先确认监听器地址及是否应用新配置。
- 看到另一个首页，检查 Host 与虚拟主机的映射。
- 静态页正常，代理页 404，先直连后端同一个路径，检查 Context 的 URI 与末尾斜线。
- 代理失败而直连正常，核对外部应用地址、进程能否从同一网络访问、超时和错误日志。若运行在不同容器，两个 127.0.0.1 指向的网络空间可能不同。

## 独立验收

保持测试入口不变，让它转发到 B 副本。给验证脚本增加预期来源参数，并记录恢复 A 的过程。

<details>
<summary>要点</summary>

先分别直连 A 和 B 并记录返回，再把代理目标改成 B 的 8412，保留 /stock/。只修改这一项，应用后让脚本对 8418 的响应断言 B。恢复到 A 后再测，目标端口变化不应要求浏览器换 URL。不要把两个独立外部应用的存在直接当作已经具备负载均衡。

</details>

[LiteSpeed 官方代理配置与虚拟主机 Context](https://docs.litespeedtech.com/lsws/cp/cpanel/rewrite-proxy/) · [LSWS 管理资料](https://docs.litespeedtech.com/lsws/)

## 分项练习

先合上示例，完成下列改写或推演，再展开核对。每次保留一份能证明结果的记录，例如测试输出、前后对照或时序图。

<a id="try-c0106"></a>

### LiteSpeed Web Server

在 LiteSpeed 中画出从监听端口到库存服务的四步，再用同一验证程序比较源站与入口。

<details>
<summary>核对做法与结果</summary>

依次核对 listener、虚拟主机映射、外部 Web Server 应用和代理上下文。若直连返回正常但代理 404，检查 Host、上下文与后端路径。拒绝连接则先查入口监听和后端地址。

[回看讲解](#learn-c0106)

</details>

---

[← 上一章](../06-caddy/README.md)　·　[从零学](../../learn/README.md)　·　[专题首页](../../README.md)　·　[按词找练习](../index.md)　·　[本章自测](../quiz.md#quiz-07)
