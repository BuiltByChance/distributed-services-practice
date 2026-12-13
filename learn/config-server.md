# 配置中心已经写了 ocean，运行中的程序为什么仍显示 blue

[专题首页](../README.md)　·　[从头学](README.md)　·　[配套实作](../practice/04-config/README.md)　·　[独立练习](../practice/04-config/README.md#try-b0611)

**第一次读代码**　[基础课](basics/README.md)　·　[术语和符号](basics/symbols.md)　·　[Java 从文件、类、方法到对象](basics/java.md)　·　[Java 集合、泛型、异常与接口](basics/java-values.md)　·　[包名、类路径、JAR 和 Maven](basics/maven.md)　·　[配置文件、缩进、环境变量与占位符](basics/config.md)

**需要时回看**　[Spring Cloud](spring-cloud.md)

同一份目录程序要在不同环境显示不同标签。如果每换一个值就修改 Java 并重新打包，既慢又容易把程序版本和环境差异搅在一起。配置中心给多个应用提供按名字、环境查配置的统一入口。第一课只发布一个无敏感信息的文字标签。

## 找到三个值分别藏在哪里

打开配套两份工程。目录程序在 `practice/02-client`，配置服务在 `practice/04-config`。

| 文件 | 关键值 | 什么时候会用 |
| --- | --- | --- |
| 02-client/src/main/resources/application.properties | catalog.label=local | 配置中心未提供相应覆盖时的本地属性 |
| 04-config/settings/catalog.properties | catalog.label=central | catalog 应用的通用配置 |
| 04-config/settings/catalog-blue.properties | catalog.label=blue | catalog 应用选择 blue 环境时的专用配置 |

`catalog` 是这里应用的名称。`blue` 是一组被选用的环境配置，Spring 中常称 profile。文件名中的短横线把二者连接起来。注意 catalog.label 恰好也有名字 catalog，这是项目自定义的属性键，并非配置中心硬性要求它必须以应用名开头。

## 第一层验证，服务器看见哪份文件

按上一节操作，保留 A、B 两个库存进程，先停掉旧的目录和网关。进入 04-config，执行 `mvn package` 和 `java -jar target/config-server-1.0.jar`。要从本章根目录启动，因为配置中的 `file:./settings/` 是相对当前工作目录的文件位置。

接着在浏览器打开下列两个地址，展开 propertySources。它是若干配置来源的列表，每一项的 source 中有实际键值。

- `http://127.0.0.1:8415/catalog/default` 应能找到 central。
- `http://127.0.0.1:8415/catalog/blue` 会有更具体环境的 blue，也可能同时列出通用文件的 central。先核对来源顺序和具体值。

Config.java 的 `@EnableConfigServer` 启用配置服务。它自己用的 `spring.profiles.active=native` 表示这里选择本地文件作为配置后端。这个 native 属于配置服务器这个进程，不能和业务客户端选择的 blue 混为一谈。

## 第二层验证，应用实际使用了什么

在目录工程 02-client 运行已经构建好的 `java -jar target/catalog-1.0.jar`。客户端的配置里有 `spring.config.import=optional:configserver:http://127.0.0.1:8415`。它在启动时尝试获取额外配置。这里 optional 允许未取得该可选源时使用本地设置继续启动。生产中若某个值不可缺少，应该单独决定失败策略。

打开 `http://127.0.0.1:8413/catalog/1`，外层 label 应为 central。停止客户端，执行 `java -jar target/catalog-1.0.jar --spring.profiles.active=blue`，再访问相同目录地址，应变为 blue。观察 Catalog.java 中构造器参数。

```java
@Value("${catalog.label}") String label
```

@Value 让 Spring 从环境中解析要提供的值。字符串里的美元符号与花括号围出属性名。创建 Catalog 对象时，解析结果被交给 label 并保存到实例字段。这个字段后来被用在目录响应中。

## 第三层验证，改动生效的时刻

只在副本中把 catalog-blue.properties 的值从 blue 改为 ocean，文件名不变。先请求 8415 的 /catalog/blue，再请求仍然运行的 8413 的 /catalog/1。这个项目中前者可以重新读到 ocean，后者仍然是实例创建时获得的 blue。停止目录进程并用相同的 blue 启动命令重启，后者才变成 ocean。恢复文件内容并重启验证恢复。

这份实验没有配置动态刷新。一次变更需要区分「文件已保存」「服务器已读到」「具体实例已采用」三件事。有多台实例时只查第一台也不够。不要把密码或真实令牌放在本练习的配置文件、截图或公共仓库中。

<details>
<summary>独立推理　只改通用文件为 green，保留环境文件的 blue，重启两种客户端会看到什么？</summary>

按本例现有配置顺序，没有指定环境的客户端会采用 green。指定 blue 的客户端仍应取较具体的 blue。先查看配置服务的两份结果，再核对两次业务响应。若结果意外，检查工作目录、当前激活的 profile、客户端有没有重启以及启动命令是否另外覆盖值。

</details>

[本地配置仓库](https://docs.spring.io/spring-cloud-config/reference/server/environment-repository/file-system-backend.html)　·　[配置客户端](https://docs.spring.io/spring-cloud-config/reference/client.html)　·　[Spring @Value](https://docs.spring.io/spring-framework/reference/core/beans/annotation-config/value-annotations.html)

## 换个情况，自己判断

配置中心的响应已经写着 ocean，应用仍显示启动时的 blue。该应用只在启动时读取且没有动态刷新。下一步怎样验证？

- **A**　核对环境与覆盖项，重启这份练习应用后再看生效值
- **B**　把页面上所有 blue 字样手工改成 ocean 就证明配置已传递
- **C**　一直刷新浏览器就会迫使服务重新加载全部配置

<details>
<summary>选好了，再看每种说法的理由</summary>

**选 A。** 配置来源改变、客户端重新获取、应用使用新值是不同阶段。这个示例需要新的读取时机。

**如果你选了 B**　手改显示会绕开配置读取过程，无法验证它有没有生效。

**如果你选了 C**　读取页面不一定触发后端重新向配置中心取值。

</details>

---

**继续动手**　[Spring Cloud Config 给同一个 JAR 选择不同环境值](../practice/04-config/README.md)　·　[独立完成一道变式](../practice/04-config/README.md#try-b0611)

**原始资料**　[Spring 文档 · 1](https://docs.spring.io/spring-cloud-config/reference/server/environment-repository.html)　·　[Spring 文档 · 2](https://docs.spring.io/spring-cloud-config/reference/client.html)

[← API 网关](api-gateway.md)　·　[专题目录](README.md)　·　[Web 服务器 →](web-server.md)
