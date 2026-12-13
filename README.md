# 微服务、网关与反向代理实战笔记

一次查书要得到书名和库存。先把两个服务画在纸上，再追踪入口、转发、超时与降级分别发生在哪里。

**第一次学**　[从保存文件、运行命令开始](learn/basics/README.md)　·　[看懂术语和符号](learn/basics/symbols.md)　·　[逐步看](learn/walk.md)　·　[第 1 篇　微服务从一个查书函数拆成两个独立程序，会多出哪些事](learn/microservices.md)　·　[全部 17 篇讲解](learn/README.md)

**短路线**　[弄清一次查书要等谁](learn/README.md)　把书名和库存拆开。模拟库存超时，让用户分清“暂时未知”和“余量为零”。

用两个库存副本贯穿整套练习。先把目录请求拆成跨进程调用并注入延迟，再按服务名取数、从统一入口路由、外置环境配置。最后把同一组上游交给不同的 Web 服务器。

**准备**　Node.js 24、Python 3.11 以上。第 2 至 4 章另需 JDK 17、Maven 3.9。Web 服务器部分按章选装。每条长期运行的命令使用一个独立终端，仅绑定本机。实验结束 Ctrl+C 或按章节说明停止自己的实例。

| 地址 | 用途 |
| --- | --- |
| 8411、8412 | 库存 A 和 B，全系列复用 |
| 8410 | Python 演示熔断与降级 |
| 8413、8414、8415 | Java 目录、网关、独立配置服务 |
| 8416、8417、8418 | NGINX、Caddy、可选 LSWS 的入口 |

[下载源码与笔记 ZIP](https://github.com/BuiltByChance/distributed-services-practice/archive/refs/heads/main.zip)　·　[首次运行指南](https://github.com/BuiltByChance/web-protocols-review/blob/main/GETTING_STARTED.md)　·　[按词查找](practice/index.md)　·　[闭卷自测](practice/quiz.md)　·　[离线阅读](https://github.com/BuiltByChance/distributed-services-practice/raw/refs/heads/main/workshop.html)　·　[18 个专题总目录](https://github.com/BuiltByChance/web-protocols-review/blob/main/WORKSHOPS.md)

**7 章 · 17 个条目 · 17 道分项练习与对应解法 · 1 道改错挑战 · 1 项综合验收**

## 按技术从头看

先看讲解中的例子，做篇末情境题，对照三种说法的理由。再合上答案自己改一个条件，到配套实作对照源码。

**01　把目录和库存拆成两个进程，亲手触发一次熔断**

[微服务架构](learn/microservices.md)　·　[分布式系统](learn/distributed-systems.md)　·　[技术异构性](learn/polyglot.md)　·　[熔断](learn/circuit-breaker.md)　·　[服务降级](learn/degradation.md)

**02　Spring Cloud 按服务名找到两个库存副本**

[Java 微服务框架](learn/java-microservices.md)　·　[Spring Cloud](learn/spring-cloud.md)　·　[服务发现](learn/service-discovery.md)　·　[声明式 HTTP 客户端](learn/declarative-client.md)

**03　Spring Cloud Gateway 只开放一条只读目录路径**

[API 网关](learn/api-gateway.md)

**04　Spring Cloud Config 给同一个 JAR 选择不同环境值**

[分布式配置中心](learn/config-server.md)

**05　NGINX 同时提供静态首页和双副本反向代理**

[Web 服务器](learn/web-server.md)　·　[反向代理](learn/reverse-proxy.md)　·　[负载均衡](learn/load-balancing.md)　·　[NGINX](learn/nginx.md)

**06　Caddy 用互斥的处理分支划分静态文件和 API**

[Caddy](learn/caddy.md)

**07　LiteSpeed Web Server 给练习虚拟主机接入库存后端**

[LiteSpeed Web Server](learn/litespeed.md)

## 第一次动手

从仓库下载 ZIP 并解压。准备 Python 3.11+，进入 [practice/01-stock](practice/01-stock/README.md)。

`python test_breaker.py`

**通过条件**　先触发熔断，再让一次探测失败，最终恢复。此步无需启动其他进程。

## 改错挑战

**[两个副本分别没超时，用户为什么等了将近两倍](practice/challenge/README.md)**　在两次只读调用间共享一个截止时间，让故障降级保留库存未知的含义。

在 `practice/challenge` 中先运行检查，观察失败再改代码。初始版本故意保留问题。Python 3.13。已验证初始实现触发失败，参考实现通过同一套 5 项检查。

## 把目录与库存服务接入同一入口，验证超时与降级

各章以对应的章节文件夹为工作目录。先预测结果，再运行示例。完成章末的改写任务后，用下方综合练习检验自己能否脱离原代码。

| 章节 | 完成时能验证什么 | 验证范围 |
| --- | --- | --- |
| [01　把目录和库存拆成两个进程，亲手触发一次熔断](practice/01-stock/README.md) | 从一次调用失败区分超时、熔断和业务降级，明确真正的零库存与未知库存。 | 实测 |
| [02　Spring Cloud 按服务名找到两个库存副本](practice/02-client/README.md) | 沿一次远程调用说明实例列表从哪来、谁选节点、谁生成 HTTP 请求，以及哪些问题仍须业务层处理。 | 实测 |
| [03　Spring Cloud Gateway 只开放一条只读目录路径](practice/03-gateway/README.md) | 让入口把 /api/catalog/1 转到 /catalog/1，同时拒绝未在路由表里开放的诊断地址。 | 实测 |
| [04　Spring Cloud Config 给同一个 JAR 选择不同环境值](practice/04-config/README.md) | 在不重新打包业务代码的情况下，把 label 从本地值切换到集中配置和指定环境值。 | 实测 |
| [05　NGINX 同时提供静态首页和双副本反向代理](practice/05-nginx/README.md) | 让同一地址既能读文件也能查询库存，通过响应头和访问日志找出实际处理请求的实例。 | 实测 |
| [06　Caddy 用互斥的处理分支划分静态文件和 API](practice/06-caddy/README.md) | 能把同一份路径契约改写成 Caddyfile，解释 handle_path 的前缀剥离和负载策略。 | 实测 |
| [07　LiteSpeed Web Server 给练习虚拟主机接入库存后端](practice/07-litespeed/README.md) | 区分监听器、虚拟主机、外部应用和代理上下文，能用入口与后端的响应差异定位问题。 | 部分实测 |

## 独立验收

画出客户端到库存的路径，先实测一次健康请求，再故意停掉一个只读副本。选择 Spring 或 Web 服务器路线，给出状态码、实际命中的实例、错误发生的一层和恢复证据。

<details>
<summary>验收要点</summary>

能区分命中了 404、路由没匹配、连接失败和等不到响应。能解释静态发现记录为何还会指向故障副本，以及为何读取请求的重试策略不能原样搬到写入。真正恢复后，至少用两次请求证明流量能回到恢复节点。最后模拟两个副本都不可用，库存不能显示为可借或确切的零。

</details>

## 怎样核对

每章开头注明实际验证的环境和边界。章内可展开概念回顾和原始资料。示例使用练习数据，真实系统还需根据版本、权限、容量与部署环境核对。

**离线复习**　解压后打开 `workshop.html`，点「入门 → 动手改代码」试运行简单的网页。可以在代码旁查语法、选择情境题答案并查看理由、在本机记录进度。首次装依赖和查阅外部资料可能需要网络。

## 接着练

[16　容器、编排与云平台](https://github.com/BuiltByChance/cloud-native-devops-review)　·　[17　服务监控、日志与前端观测](https://github.com/BuiltByChance/observability-practice)

[跨专题总目录](https://github.com/BuiltByChance/web-protocols-review/blob/main/WORKSHOPS.md)　·　[双窗口综合项目](https://github.com/BuiltByChance/web-protocols-review/blob/main/practice/project/README.md)
