# 微服务、网关与反向代理 · 从头学

[专题首页](../README.md)　·　[从保存文件开始](basics/README.md)　·　[查语法](basics/symbols.md)　·　[逐步看](walk.md)　·　[按词找练习](../practice/index.md)　·　[闭卷自测](../practice/quiz.md)

一次查书要得到书名和库存。先把两个服务画在纸上，再追踪入口、转发、超时与降级分别发生在哪里。

## 先完成一件小事　弄清一次查书要等谁

[从本机地址到 HTTP 请求与 JSON 响应](basics/network.md) → [进程、日志、端口、磁盘与容器](basics/ops.md) → [微服务架构](microservices.md) → [分布式系统](distributed-systems.md) → [服务降级](degradation.md)

把书名和库存拆开。模拟库存超时，让用户分清“暂时未知”和“余量为零”。

## 逐篇学习

第一次读代码，先按 [基础课目录](basics/README.md) 选择要补的写法。每篇开头给出本篇会用到的基础。遇到长程序先跟一组明确输入，看执行到哪一行时结果发生变化。每篇结尾有一道情境题，先选答案，再展开三种说法的理由，最后独立修改配套程序。

| 顺序 | 这篇解决什么问题 | 动手 |
| ---: | --- | --- |
| 01 | [微服务从一个查书函数拆成两个独立程序，会多出哪些事](microservices.md) | [实作 01](../practice/01-stock/README.md#learn-b0601) · [自己试](../practice/01-stock/README.md#try-b0601) |
| 02 | [分布式系统里的超时为什么不能当作“对方没有执行”](distributed-systems.md) | [实作 01](../practice/01-stock/README.md#learn-b0602) · [自己试](../practice/01-stock/README.md#try-b0602) |
| 03 | [技术异构性，为什么 Python 能读 Node.js 返回的对象](polyglot.md) | [实作 01](../practice/01-stock/README.md#learn-b0603) · [自己试](../practice/01-stock/README.md#try-b0603) |
| 04 | [熔断怎样决定下一次请求还要不要发](circuit-breaker.md) | [实作 01](../practice/01-stock/README.md#learn-b0604) · [自己试](../practice/01-stock/README.md#try-b0604) |
| 05 | [服务降级为什么要区分“库存 0”和“不知道库存”](degradation.md) | [实作 01](../practice/01-stock/README.md#learn-b0605) · [自己试](../practice/01-stock/README.md#try-b0605) |
| 06 | [Java 微服务框架替一次远程查询准备了什么](java-microservices.md) | [实作 02](../practice/02-client/README.md#learn-b0606) · [自己试](../practice/02-client/README.md#try-b0606) |
| 07 | [Spring Cloud 把目录应用接到两个库存副本，先读懂一份启动配置](spring-cloud.md) | [实作 02](../practice/02-client/README.md#learn-b0607) · [自己试](../practice/02-client/README.md#try-b0607) |
| 08 | [服务发现给了两个地址，为什么关掉 B 它还在清单中](service-discovery.md) | [实作 02](../practice/02-client/README.md#learn-b0608) · [自己试](../practice/02-client/README.md#try-b0608) |
| 09 | [声明式 HTTP 客户端怎样把 stock.find(2) 变成一次远程 GET](declarative-client.md) | [实作 02](../practice/02-client/README.md#learn-b0610) · [自己试](../practice/02-client/README.md#try-b0610) |
| 10 | [API 网关从 /api/catalog/1 去掉一段路径，为什么有两种 404](api-gateway.md) | [实作 03](../practice/03-gateway/README.md#learn-b0609) · [自己试](../practice/03-gateway/README.md#try-b0609) |
| 11 | [配置中心已经写了 ocean，运行中的程序为什么仍显示 blue](config-server.md) | [实作 04](../practice/04-config/README.md#learn-b0611) · [自己试](../practice/04-config/README.md#try-b0611) |
| 12 | [Web 服务器怎样从一个地址找到磁盘上的文件](web-server.md) | [实作 05](../practice/05-nginx/README.md#learn-c0101) · [自己试](../practice/05-nginx/README.md#try-c0101) |
| 13 | [反向代理为什么可以让浏览器访问 8416，实际查书的却是 8411](reverse-proxy.md) | [实作 05](../practice/05-nginx/README.md#learn-c0103) · [自己试](../practice/05-nginx/README.md#try-c0103) |
| 14 | [负载均衡把 12 次查询分给 A、B，怎样知道它真的生效](load-balancing.md) | [实作 05](../practice/05-nginx/README.md#learn-c0104) · [自己试](../practice/05-nginx/README.md#try-c0104) |
| 15 | [NGINX 从只回一句话，做到同一端口既能打开网页又能查库存](nginx.md) | [实作 05](../practice/05-nginx/README.md#learn-c0102) · [自己试](../practice/05-nginx/README.md#try-c0102) |
| 16 | [Caddy 用两个 handle 分清静态文件和要转发的库存](caddy.md) | [实作 06](../practice/06-caddy/README.md#learn-c0105) · [自己试](../practice/06-caddy/README.md#try-c0105) |
| 17 | [LiteSpeed Web Server 怎样把一个网站里的 /stock/ 交给后端](litespeed.md) | [实作 07](../practice/07-litespeed/README.md#learn-c0106) · [自己试](../practice/07-litespeed/README.md#try-c0106) |

---

[专题首页](../README.md)　·　[从保存文件开始](basics/README.md)　·　[查语法](basics/symbols.md)　·　[逐步看](walk.md)　·　[按词找练习](../practice/index.md)　·　[闭卷自测](../practice/quiz.md)
