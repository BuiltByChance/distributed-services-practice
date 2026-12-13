# 微服务、网关与反向代理 · 自测

[回到专题首页](../README.md)　·　[按词找练习](index.md)

先回答，再展开核对。能解释原理后，回到对应小节，改动一个输入或条件，预测并检查结果。

[改错挑战 · 两个副本分别没超时，用户为什么等了将近两倍](challenge/README.md)

<a id="quiz-01"></a>

## [01　把目录和库存拆成两个进程，亲手触发一次熔断](01-stock/README.md)

**1**　目录与借阅已经运行在两个进程中，为什么仍可能无法独立演进？

<details>
<summary>展开核对</summary>

**[微服务架构（Microservices）](01-stock/README.md#learn-b0601)**　围绕业务能力拆分能独立开发和部署的服务。各服务管理自己的数据和内部实现，借助明确的接口或事件对外协作。

目录服务可独立发布检索改进。借阅服务通过目录接口取书目信息，不必同时部署新版检索代码。

服务拆分会引入网络故障和数据一致性成本。若每次改动都要求多个服务按顺序同步上线，应重新检查业务边界。

[用具体任务验证](01-stock/README.md#try-b0601)

</details>

**2**　库存请求已经超时，为什么换一个新请求标识重试可能多扣一本书？

<details>
<summary>展开核对</summary>

**[分布式系统（Distributed Systems）](01-stock/README.md#learn-b0602)**　多个节点通过消息协作，节点与网络可能独立发生故障。调用方在期限内没有收到响应，只能确定自己没拿到结果。

库存服务已扣减并提交，回程响应却丢失。重试时沿用同一个借阅请求标识，由接收方识别重复操作并返回相应结果。

重试会增加负载，还可能造成重复写入。接收端应让去重记录与业务修改保持一致，同一个标识也不能复用于另一笔借阅。

[用具体任务验证](01-stock/README.md#try-b0602)

</details>

**3**　两种语言都能解析 JSON，为什么仍要专门约定图书编号的类型？

<details>
<summary>展开核对</summary>

**[技术异构性（Polyglot Programming）](01-stock/README.md#learn-b0603)**　不同服务可根据负载、工具和团队经验选择语言、框架与数据存储。稳定的外部契约允许实现细节各自变化。

Java 服务记录借阅事件，Python 服务生成推荐。双方约定图书编号是字符串，避免 `"0042"` 被某一端转成整数后丢失前导零。

语言越多，构建、依赖升级、日志规范与排障成本越高。只有能明确说明收益时，才值得额外维护另一套运行环境。

[用具体任务验证](01-stock/README.md#try-b0603)

</details>

**4**　为什么熔断冷却期结束后要先放行少量请求？

<details>
<summary>展开核对</summary>

**[熔断（Circuit Breaker）](01-stock/README.md#learn-b0604)**　关闭时放行远程调用。失败达到阈值后打开，快速拒绝一段时间。随后进入半开状态，放行少量探测请求，再据结果恢复或重新打开。

推荐服务持续超时，熔断器打开后新请求不再排队等待它。冷却期过后先试少量请求，恢复稳定再放行正常流量。

熔断决定是否发起调用，重试决定失败后是否再发，降级决定给用户什么结果。三种措施可以搭配，但要分别设计。

[用具体任务验证](01-stock/README.md#try-b0604)

</details>

**5**　为什么推荐栏可用缓存兜底，确认借阅时却不能用上次库存直接承诺成功？

<details>
<summary>展开核对</summary>

**[服务降级（Graceful Degradation）](01-stock/README.md#learn-b0605)**　资源紧张或依赖不可用时，减少返回的数据、改用成本更低的计算，或暂时关闭次要功能，优先维持核心流程。

个性化推荐超时，可展示带更新时间的热门书单。若扣减库存的结果未知，则显示“正在确认”并提供结果查询。

备选结果必须符合业务含义。推荐可以采用旧结果，借阅成功却必须有可靠凭据。还要观察降级比例，以免长期掩盖故障。

[用具体任务验证](01-stock/README.md#try-b0605)

</details>

<a id="quiz-02"></a>

## [02　Spring Cloud 按服务名找到两个库存副本](02-client/README.md)

**6**　一个 Spring Boot 工程包含全部借阅和目录业务，凭依赖能判断它是微服务吗？

<details>
<summary>展开核对</summary>

**[Java 微服务框架](02-client/README.md#learn-b0606)**　为 Java 服务提供启动、HTTP 接口、配置和管理等运行能力，通常借助配套组件处理跨进程通信、服务定位和故障隔离。

可以先用 Spring Boot 做一个单独运行的书目查询服务，新增第二个服务后，再根据访问方式决定是否需要服务发现或统一网关。

是否属于微服务取决于业务和发布边界。仅添加一套依赖，仍可能得到一个集中发布的单体应用。

[用具体任务验证](02-client/README.md#try-b0606)

</details>

**7**　两个服务只需要集中读取配置，是否必须同时引入网关与注册中心？

<details>
<summary>展开核对</summary>

**[Spring Cloud](02-client/README.md#learn-b0607)**　一组建立在 Spring 生态之上的项目，为分布式应用提供配置管理、服务发现、路由等常见能力。可根据需求选择具体组件。

已有两个 Spring Boot 服务只想共享外部配置时，可先引入 Config。以后需要统一入口时，再评估 Gateway。

需要核对 Spring Boot 与 Spring Cloud 发布系列的兼容关系，并用依赖管理清单统一组件版本，避免逐个猜版本。

[用具体任务验证](02-client/README.md#try-b0607)

</details>

**8**　拿到一个实例地址后，为什么还要单独设计超时和故障处理？

<details>
<summary>展开核对</summary>

**[服务发现（Service Discovery）](02-client/README.md#learn-b0608)**　把逻辑服务名解析为当前可用的候选实例地址。应用可通过服务注册表或平台提供的发现机制获取实例列表，再由负载均衡策略选择目标。

调用方查找 `inventory` 得到两个地址。扩容后列表可能出现第三个实例，调用方不必为每次扩容修改固定地址。

发现结果可能有缓存或传播延迟。已选中的实例也可能临时失效，客户端仍需设置超时并处理失败。

[用具体任务验证](02-client/README.md#try-b0608)

</details>

**9**　查书方法看起来和本地调用相同，为什么仍需专门处理超时？

<details>
<summary>展开核对</summary>

**[声明式 HTTP 客户端（Declarative HTTP Client）](02-client/README.md#learn-b0610)**　用接口和注解描述 HTTP 方法、路径、参数与返回类型，框架生成客户端代理，把方法调用转换为网络交互。

Spring HTTP Service Clients 可以在接口方法上标记 `@GetExchange("/books/{id}")`。调用代理时将编号填入路径，再把响应转换为对象。

本地方法外观容易隐藏超时等远程故障。Spring Cloud OpenFeign 已进入功能完备维护阶段，官方建议考虑迁移到 Spring HTTP Service Clients。

[用具体任务验证](02-client/README.md#try-b0610)

</details>

<a id="quiz-03"></a>

## [03　Spring Cloud Gateway 只开放一条只读目录路径](03-gateway/README.md)

**10**　记录请求耗时与判断是否允许续借，分别适合放在哪一层？

<details>
<summary>展开核对</summary>

**[API 网关（API Gateway）](03-gateway/README.md#learn-b0609)**　网关作为访问多个后端的统一入口，根据路径等条件匹配路由。过滤器可在转发前处理请求，也可在后端返回后处理响应。

把 `/api/books/**` 转到目录服务，`/api/loans/**` 转到借阅服务。网关可在两类请求前后统一记录处理时间。

借阅资格和库存规则应由对应业务服务负责。将这些规则集中到网关会让它和每个服务的发布紧密耦合。

[用具体任务验证](03-gateway/README.md#try-b0609)

</details>

<a id="quiz-04"></a>

## [04　Spring Cloud Config 给同一个 JAR 选择不同环境值](04-config/README.md)

**11**　为什么配置已提交，运行中的两个借阅实例仍可能使用不同期限？

<details>
<summary>展开核对</summary>

**[分布式配置中心（Distributed Config Center）](04-config/README.md#learn-b0611)**　集中维护多个应用的外部配置。Spring Cloud Config 可按应用名、运行环境和版本标签选取配置，客户端在启动等阶段读取并应用。

给 `loans` 的测试环境设置较短的借阅期限，生产环境保留正常期限。两者可使用同一构建产物，启动时读取不同配置。

配置仓库中的修改何时生效取决于客户端的读取、刷新和重启策略。变更后要核实各实例实际使用的值。

[用具体任务验证](04-config/README.md#try-b0611)

</details>

<a id="quiz-05"></a>

## [05　NGINX 同时提供静态首页和双副本反向代理](05-nginx/README.md)

**12**　为什么首页加载成功不足以证明查询接口正常？

<details>
<summary>展开核对</summary>

**[Web 服务器（Web Server）](05-nginx/README.md#learn-c0101)**　在网络上接收 HTTP 请求并返回响应的软件，也可指承载它的机器。既能直接提供静态文件，也能把动态请求交给其他程序。

请求 `/logo.svg` 时读取磁盘文件，请求 `/books` 时把请求交给查数据库的应用。两个响应共享外部域名。

静态文件可用只说明对应访问路径正常。动态请求还依赖上游服务、网络和数据源。

[用具体任务验证](05-nginx/README.md#try-c0101)

</details>

**13**　配置检查成功而接口仍然 404，接下来要对照哪两条路径？

<details>
<summary>展开核对</summary>

**[NGINX（Nginx）](05-nginx/README.md#learn-c0102)**　主进程管理配置与工作进程，工作进程以事件驱动方式处理连接。HTTP 配置可按主机与路径选择文件服务、代理等行为。

同一个 server 内让 `location /images/` 读取文件，`location /api/` 用 proxy_pass 交给应用。修改后先用 `nginx -t` 检查再平滑重载。

语法检查通过不代表目标可达。还要比较请求匹配的配置、转发后的 URI 和上游日志。

[用具体任务验证](05-nginx/README.md#try-c0102)

</details>

**14**　后端只接受 /books，普通 /api/ 前缀代理怎样去掉这段前缀？

<details>
<summary>展开核对</summary>

**[反向代理（Reverse Proxy）](05-nginx/README.md#learn-c0103)**　代理代表服务端接收外部请求，选定上游后转发，再把响应送回客户端。它可以统一处理 TLS、路由、缓冲与头部传递。

在普通前缀 `location /api/` 下，`proxy_pass http://app/;` 将 `/api/books` 转为 `/books`。若写 `proxy_pass http://app;`，原请求路径通常保留。

有无 URI 会改变前缀替换规则。正则 location、变量或 rewrite 另有约束，不能只凭尾斜杠套用结论。

[用具体任务验证](05-nginx/README.md#try-c0103)

</details>

**15**　为什么平均分配请求后，某个副本仍可能比另一个繁忙？

<details>
<summary>展开核对</summary>

**[负载均衡（Load Balancing）](05-nginx/README.md#learn-c0104)**　在多个可用实例之间分配流量。可按轮询、权重或活跃连接等选择上游，目的在于分担处理压力并容纳实例变化。

在稳定、无故障的加权轮询中，A 的权重为 2、B 为 1，长期请求数大约是二比一。若请求耗时差异很大，需再看连接和延迟。

请求数相近不保证负载一致。会话若只存在单机，切换副本还会丢失上下文。

[用具体任务验证](05-nginx/README.md#try-c0104)

</details>

<a id="quiz-06"></a>

## [06　Caddy 用互斥的处理分支划分静态文件和 API](06-caddy/README.md)

**16**　为什么站点有证书，另一台设备却仍提示不受信任？

<details>
<summary>展开核对</summary>

**[Caddy](06-caddy/README.md#learn-c0105)**　支持自动 HTTPS 的 Web 服务器。为符合条件的站点管理证书和续期，并通常建立从 HTTP 到 HTTPS 的重定向。

站点配置写入可公开验证的域名和 `reverse_proxy localhost:8080`，Caddy 对外处理加密连接，应用监听本地端口。

自动化仍依赖域名解析、验证方式、网络条件与证书存储。内部域名使用本地签发时，客户端也要信任相应根证书。

[用具体任务验证](06-caddy/README.md#try-c0105)

</details>

<a id="quiz-07"></a>

## [07　LiteSpeed Web Server 给练习虚拟主机接入库存后端](07-litespeed/README.md)

**17**　为何迁移成功不能只用一个匿名静态首页验收？

<details>
<summary>展开核对</summary>

**[LiteSpeed Web Server](07-litespeed/README.md#learn-c0106)**　面向网站托管的 Web 服务器，商业版提供与 Apache 配置兼容的能力，可配合 PHP 处理器、控制面板和页面缓存工作。

迁移现有 PHP 站点时，分别检查重写后的文章地址、动态脚本执行和登录后的个性化页面，再测试匿名页缓存。

LiteSpeed Web Server 与 OpenLiteSpeed 在配置和功能上有差别。迁移前要按具体版本核对兼容范围。

[用具体任务验证](07-litespeed/README.md#try-c0106)

</details>
