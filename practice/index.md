# 微服务、网关与反向代理 · 技术与任务对照

[回到专题首页](../README.md)　·　[闭卷自测](quiz.md)

按技术名搜索，点左栏进入对应操作。右栏直达规范、官方手册、维护方文档或原始论文。

[改错挑战 · 两个副本分别没超时，用户为什么等了将近两倍](challenge/README.md)

## [01　把目录和库存拆成两个进程，亲手触发一次熔断](01-stock/README.md)

| 技术或概念 | 动手验证 | 资料 |
| --- | --- | --- |
| [微服务架构（Microservices）](01-stock/README.md#learn-b0601) | [做题](01-stock/README.md#try-b0601) | [Microsoft Learn](https://learn.microsoft.com/en-us/azure/architecture/guide/architecture-styles/microservices) |
| [分布式系统（Distributed Systems）](01-stock/README.md#learn-b0602) | [做题](01-stock/README.md#try-b0602) | [AWS · 1](https://aws.amazon.com/builders-library/challenges-with-distributed-systems/)　·　[AWS · 2](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/) |
| [技术异构性（Polyglot Programming）](01-stock/README.md#learn-b0603) | [做题](01-stock/README.md#try-b0603) | [Microsoft Learn](https://learn.microsoft.com/en-us/azure/architecture/guide/architecture-styles/microservices) |
| [熔断（Circuit Breaker）](01-stock/README.md#learn-b0604) | [做题](01-stock/README.md#try-b0604) | [Microsoft Learn](https://learn.microsoft.com/en-us/azure/architecture/patterns/circuit-breaker) |
| [服务降级（Graceful Degradation）](01-stock/README.md#learn-b0605) | [做题](01-stock/README.md#try-b0605) | [sre.google](https://sre.google/sre-book/handling-overload/) |

## [02　Spring Cloud 按服务名找到两个库存副本](02-client/README.md)

| 技术或概念 | 动手验证 | 资料 |
| --- | --- | --- |
| [Java 微服务框架](02-client/README.md#learn-b0606) | [做题](02-client/README.md#try-b0606) | [spring.io](https://spring.io/microservices/)　·　[Microsoft Learn](https://learn.microsoft.com/en-us/azure/architecture/guide/architecture-styles/microservices) |
| [Spring Cloud](02-client/README.md#learn-b0607) | [做题](02-client/README.md#try-b0607) | [spring.io](https://spring.io/projects/spring-cloud) |
| [服务发现（Service Discovery）](02-client/README.md#learn-b0608) | [做题](02-client/README.md#try-b0608) | [Spring 文档 · 1](https://docs.spring.io/spring-cloud-commons/reference/spring-cloud-commons/common-abstractions.html)　·　[Spring 文档 · 2](https://docs.spring.io/spring-cloud-commons/reference/spring-cloud-commons/loadbalancer.html) |
| [声明式 HTTP 客户端（Declarative HTTP Client）](02-client/README.md#learn-b0610) | [做题](02-client/README.md#try-b0610) | [Spring 文档 · 1](https://docs.spring.io/spring-framework/reference/integration/rest-clients.html)　·　[Spring 文档 · 2](https://docs.spring.io/spring-cloud-openfeign/reference/) |

## [03　Spring Cloud Gateway 只开放一条只读目录路径](03-gateway/README.md)

| 技术或概念 | 动手验证 | 资料 |
| --- | --- | --- |
| [API 网关（API Gateway）](03-gateway/README.md#learn-b0609) | [做题](03-gateway/README.md#try-b0609) | [Spring 文档](https://docs.spring.io/spring-cloud-gateway/reference/spring-cloud-gateway-server-webflux/how-it-works.html) |

## [04　Spring Cloud Config 给同一个 JAR 选择不同环境值](04-config/README.md)

| 技术或概念 | 动手验证 | 资料 |
| --- | --- | --- |
| [分布式配置中心（Distributed Config Center）](04-config/README.md#learn-b0611) | [做题](04-config/README.md#try-b0611) | [Spring 文档 · 1](https://docs.spring.io/spring-cloud-config/reference/server/environment-repository.html)　·　[Spring 文档 · 2](https://docs.spring.io/spring-cloud-config/reference/client.html) |

## [05　NGINX 同时提供静态首页和双副本反向代理](05-nginx/README.md)

| 技术或概念 | 动手验证 | 资料 |
| --- | --- | --- |
| [Web 服务器（Web Server）](05-nginx/README.md#learn-c0101) | [做题](05-nginx/README.md#try-c0101) | [MDN](https://developer.mozilla.org/en-US/docs/Learn_web_development/Howto/Web_mechanics/What_is_a_web_server) |
| [NGINX（Nginx）](05-nginx/README.md#learn-c0102) | [做题](05-nginx/README.md#try-c0102) | [nginx.org](https://nginx.org/en/docs/beginners_guide.html) |
| [反向代理（Reverse Proxy）](05-nginx/README.md#learn-c0103) | [做题](05-nginx/README.md#try-c0103) | [nginx.org](https://nginx.org/en/docs/http/ngx_http_proxy_module.html#proxy_pass) |
| [负载均衡（Load Balancing）](05-nginx/README.md#learn-c0104) | [做题](05-nginx/README.md#try-c0104) | [nginx.org](https://nginx.org/en/docs/http/load_balancing.html) |

## [06　Caddy 用互斥的处理分支划分静态文件和 API](06-caddy/README.md)

| 技术或概念 | 动手验证 | 资料 |
| --- | --- | --- |
| [Caddy](06-caddy/README.md#learn-c0105) | [做题](06-caddy/README.md#try-c0105) | [caddyserver.com](https://caddyserver.com/docs/automatic-https) |

## [07　LiteSpeed Web Server 给练习虚拟主机接入库存后端](07-litespeed/README.md)

| 技术或概念 | 动手验证 | 资料 |
| --- | --- | --- |
| [LiteSpeed Web Server](07-litespeed/README.md#learn-c0106) | [做题](07-litespeed/README.md#try-c0106) | [docs.litespeedtech.com · 1](https://docs.litespeedtech.com/lsws/)　·　[docs.litespeedtech.com · 2](https://docs.litespeedtech.com/) |
