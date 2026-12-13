# Spring Cloud 把目录应用接到两个库存副本，先读懂一份启动配置

[专题首页](../README.md)　·　[从头学](README.md)　·　[配套实作](../practice/02-client/README.md)　·　[独立练习](../practice/02-client/README.md#try-b0607)

**第一次读代码**　[基础课](basics/README.md)　·　[术语和符号](basics/symbols.md)　·　[Java 从文件、类、方法到对象](basics/java.md)　·　[Java 集合、泛型、异常与接口](basics/java-values.md)　·　[包名、类路径、JAR 和 Maven](basics/maven.md)　·　[配置文件、缩进、环境变量与占位符](basics/config.md)

**需要时回看**　[Java 微服务框架](java-microservices.md)　·　[Spring Boot](https://github.com/BuiltByChance/java-spring-practice/blob/main/learn/spring-boot.md)

目标是在浏览器里反复访问同一个 /catalog/1，却能看到请求有时交给 A、有时交给 B。库存代码不变，目录代码通过一个服务名查找地址。Spring Cloud 是一组支持分布式应用常见任务的项目。这里先只使用服务发现、客户端负载均衡、远程接口调用与可选集中配置。每一种都有不同的责任。

## 用三个终端启动最小组合

先停掉前面 Python 的 catalog.py。如果 A 仍在正常运行就留着。用两份终端进入 `practice/01-stock`，每个终端各运行一条命令。

```sh
node stock.mjs 8411 A
node stock.mjs 8412 B
```

这是同一份库存程序的两次运行，各有自己的内存和监听端口，运行的这一份叫实例。先在浏览器分别打开 8411 和 8412 的 /stock/1，核对 source 字段不同。

第三个终端进入 `practice/02-client`。使用 JDK 17、Maven 3.9。执行 `mvn package`，完成后运行 `java -jar target/catalog-1.0.jar`。本节先不开 8415 配置服务。启动时若看到读取可选配置失败，随后仍然显示 Started 并能访问接口，先保留日志稍后对照。若启动已中断则查看末尾的具体原因。

访问 `http://127.0.0.1:8413/sources`，再多次访问 `http://127.0.0.1:8413/catalog/1`。也可以重复执行 `curl -i http://127.0.0.1:8413/catalog/1`。典型的结果可读作下面的结构，字段顺序可以不同。

```json
{"label":"local","stock":{"id":"1","left":2,"source":"A"}}
```

外层 label 属于目录程序，stock 是从另一个应用读取的对象。source 只代表哪一份库存程序给了结果。可能第一次就是 B。重点是多次访问两个实例都能看到。

## 一行属性能告诉你什么

打开 src/main/resources/application.properties。这种文件按行写键和值，第一处等号把名字和内容分开。

| 键或局部片段 | 读法 |
| --- | --- |
| spring.application.name=catalog | 当前 Java 应用的逻辑名称 |
| server.port=8413 | 当前目录应用监听的端口 |
| simple.instances.stock[0].uri | stock 实例列表第 0 项的完整地址，另有第 1 项 |
| openfeign.client.config.stock.readTimeout | 为名为 stock 的客户端配置读取超时，本例数值 1200 毫秒 |
| spring.config.import=optional:configserver:… | 启动时尝试从指定配置服务取得额外属性，配置源不是必需的 |
| catalog.label=local | 项目自己定义的标签，便于判断配置取自哪里 |

再看 pom.xml。Boot 的父项目组织应用构建，Cloud 的 spring-cloud-dependencies 管理相关组件的版本组合。starter 是引入某组功能的依赖入口。本项目按已有可工作的组合锁定版本。随意只改其中一个大版本可能导致启动前的兼容检查失败，升级要一起查支持表和对应模块说明。

## 用一次失败给各部分划边界

查询 /catalog/9。现在两个实例都工作，书不存在，目录按代码返回 404。接着停止 B，再查 /sources。它仍会列出两个地址，因为本课使用静态实例清单。连续查询正常书号可能出现失败。配置了多个实例并不自动保证每次调用都成功。恢复 B，保证下一篇仍有两个实例。

<details>
<summary>检查理解　如果只改 catalog.label=classroom，能改变谁接收了库存请求吗？</summary>

停止目录程序，保证配置服务器未运行，在副本修改文件、重新打包并启动。外层 label 应变成 classroom，内层来源仍可出现 A 或 B。要改变来源清单应检查 stock 的实例属性。要改变目录自己对外的端口则改 server.port。这三个设置分属不同问题。

</details>

[Spring Cloud 项目与版本组合](https://spring.io/projects/spring-cloud)　·　[支持版本表](https://github.com/spring-cloud/spring-cloud-release/wiki/Supported-Versions)　·　[OpenFeign 的配置](https://docs.spring.io/spring-cloud-openfeign/reference/spring-cloud-openfeign.html)

## 换个情况，自己判断

库存实例 A、B 各自返回自己的标记。多次请求同一个目录地址，看到标记交替出现，哪种解释符合本章配置？

- **A**　目录通过一个服务名获得候选清单，调用时再选择具体实例
- **B**　浏览器在每次请求前改写了目录应用的配置文件
- **C**　Spring Cloud 自动把两个数据库同步成一份

<details>
<summary>选好了，再看每种说法的理由</summary>

**选 A。** 服务发现回答可选目标有哪些，负载均衡决定这一次使用哪个，两者可以和同一个客户端配合。

**如果你选了 B**　浏览器一直请求相同的目录地址，选择库存目标发生在目录这一侧。

**如果你选了 C**　实例标记能提示请求交给谁。仅靠这些标记无法推断持久数据怎样同步。

</details>

---

**继续动手**　[Spring Cloud 按服务名找到两个库存副本](../practice/02-client/README.md)　·　[独立完成一道变式](../practice/02-client/README.md#try-b0607)

**原始资料**　[spring.io](https://spring.io/projects/spring-cloud)

[← Java 微服务框架](java-microservices.md)　·　[专题目录](README.md)　·　[服务发现 →](service-discovery.md)
