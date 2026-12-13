# API 网关从 /api/catalog/1 去掉一段路径，为什么有两种 404

[专题首页](../README.md)　·　[从头学](README.md)　·　[配套实作](../practice/03-gateway/README.md)　·　[独立练习](../practice/03-gateway/README.md#try-b0609)

**第一次读代码**　[基础课](basics/README.md)　·　[术语和符号](basics/symbols.md)　·　[Java 从文件、类、方法到对象](basics/java.md)　·　[Java 集合、泛型、异常与接口](basics/java-values.md)　·　[包名、类路径、JAR 和 Maven](basics/maven.md)　·　[配置文件、缩进、环境变量与占位符](basics/config.md)

**需要时回看**　[Spring Cloud](spring-cloud.md)　·　[声明式 HTTP 客户端](declarative-client.md)

目录程序对内提供 /catalog/1 和 /sources。希望读者从统一入口访问 /api/catalog/1，但不通过这个入口访问诊断信息。可以在读者和后端之间加一个程序，按请求方法、路径等规则决定是否转发，必要时调整请求和响应。这个统一的 API 入口叫网关。

## 先确认原地址正确

按照 `practice/02-client` 的实作启动库存 A、B 和 8413 的目录。先直接访问 `http://127.0.0.1:8413/catalog/1`，看见库存才继续。另开终端进入 `practice/03-gateway`，执行 `mvn package` 和 `java -jar target/gateway-1.0.jar`。新应用在 8414 接收请求。

执行 `curl -i http://127.0.0.1:8414/api/catalog/1`。PowerShell 可用 curl.exe。响应状态应为 200，其中 X-Route 头为 catalog-read。为什么客户端带了 api，后端却只接受 catalog？打开 src/main/resources/application.yml，找到 routes。这里只摘出其中的一个列表项。

```yaml
- id: catalog-read
  uri: http://127.0.0.1:8413
  predicates:
    - Path=/api/catalog/**
    - Method=GET
  filters:
    - StripPrefix=1
    - AddResponseHeader=X-Route, catalog-read
```

这是 YAML。行首短横线表示列表中的一个元素，缩进决定哪些内容在同一项里。`id: catalog-read` 给整条路由一个名字。uri 是要去的上游地址，上游就是接下来替入口处理请求的服务。predicates 是匹配条件的集合，条件只回答真或假，也叫谓词。本例要求路径与方法两个条件都成立。`**` 允许匹配这个前缀下的多级路径。

filters 是命中后的处理步骤。StripPrefix=1 要去掉开头一个完整路径段 api，不是删一个字母。于是 /api/catalog/1 交给 8413 时变成 /catalog/1。AddResponseHeader 给返回结果加上这条规则独有的标记。

## 两个相同状态，出错的位置不一样

逐一运行以下命令，观察状态和 X-Route 是否出现。

```sh
curl -i http://127.0.0.1:8414/api/catalog/9
curl -i http://127.0.0.1:8414/api/sources
curl -i -X POST http://127.0.0.1:8414/api/catalog/1
```

第一条路径命中，目录接到了 /catalog/9，书不存在，返回 404。响应仍可以看到本例设置的 X-Route。第二条路径未满足网关条件，返回 404，不会经过这条路由的加头步骤。第三条的路径虽然合适，方法却是 POST，不应成功。可以再直连 8413 的 /sources，验证它本身存在。

这里是用路由标记辅助定位。正式系统还要结合请求日志与追踪标识。单单没有在网关列出某条路径，并不能保证其他地址或网络路径也无法访问它。实际应用还要独立做相应的身份和权限校验。

## 增加一条新版的读取路径

目标是让 /v2/catalog/1 指向相同的目录，保留原入口，两者有不同标记。停止网关，仅修改练习副本。下方作为第二个列表项，第一行要与原来的 - id 对齐，保留外层 spring.cloud.gateway.server.webflux.routes 的结构。

```yaml
- id: catalog-v2
  uri: http://127.0.0.1:8413
  predicates:
    - Path=/v2/catalog/**
    - Method=GET
  filters:
    - StripPrefix=1
    - AddResponseHeader=X-Route, catalog-v2
```

重新打包启动。两条路径查询库存相同，响应头分别为 catalog-read 与 catalog-v2。还要验证 /v2/sources 与向 /v2/catalog/1 发 POST 仍不能匹配。

<details>
<summary>排查题　如果保留 /v2/catalog/** 但将 StripPrefix 改成 2，后端将收到什么？</summary>

原路径 /v2/catalog/1 依次去掉 v2 和 catalog 两段，剩 /1。网关仍然命中，目录却没有 /1 这个映射。比较直接请求 8413 的 /1 和 /catalog/1，恢复 StripPrefix=1。匹配条件和转发后的路径要分别检查。

</details>

[Gateway Server WebFlux 配置](https://docs.spring.io/spring-cloud-gateway/reference/spring-cloud-gateway-server-webflux/configuration.html)　·　[StripPrefix](https://docs.spring.io/spring-cloud-gateway/reference/spring-cloud-gateway-server-webflux/gatewayfilter-factories/stripprefix-factory.html)

## 换个情况，自己判断

读请求 /api/catalog/9 收到 404，但响应里带着本例 X-Route 的 catalog-read 标记。应先确认哪件事？

- **A**　只要把 StripPrefix=1 改成 2 就能找到同一本书
- **B**　所有 404 都表示网关没有匹配任何规则
- **C**　核对转发后的 /catalog/9 和书目状态

<details>
<summary>选好了，再看每种说法的理由</summary>

**选 C。** 网关匹配成功仍可能从上游收到 404。标记和后端直连结果可以帮助分辨来源。

**如果你选了 A**　去掉两个路径段只剩 /9，和目录要求的 /catalog/9 不再一致。

**如果你选了 B**　下游应用也能返回 404，本例还留下了命中这条路由的标记。

</details>

---

**继续动手**　[Spring Cloud Gateway 只开放一条只读目录路径](../practice/03-gateway/README.md)　·　[独立完成一道变式](../practice/03-gateway/README.md#try-b0609)

**原始资料**　[Spring 文档](https://docs.spring.io/spring-cloud-gateway/reference/spring-cloud-gateway-server-webflux/how-it-works.html)

[← 声明式 HTTP 客户端](declarative-client.md)　·　[专题目录](README.md)　·　[分布式配置中心 →](config-server.md)
