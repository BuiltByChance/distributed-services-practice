# 04　Spring Cloud Config 给同一个 JAR 选择不同环境值

[← 上一章](../03-gateway/README.md)　·　[从零学](../../learn/README.md)　·　[专题首页](../../README.md)　·　[按词找练习](../index.md)　·　[本章自测](../quiz.md#quiz-04)　·　[下一章 →](../05-nginx/README.md)

**验收目标**　在不重新打包业务代码的情况下，把 label 从本地值切换到集中配置和指定环境值。

**实测**　Config Server 本地文件后端，分别以 default 与 blue 启动目录客户端，验证优先级和实际响应

<details>
<summary>本章文件 · 5 份</summary>

- [pom.xml](pom.xml)
- [settings/catalog-blue.properties](settings/catalog-blue.properties)
- [settings/catalog.properties](settings/catalog.properties)
- [src/main/java/study/Config.java](src/main/java/study/Config.java)
- [src/main/resources/application.properties](src/main/resources/application.properties)

</details>

<a id="learn-b0611"></a>

**先读懂这一步**　[分布式配置中心](../../learn/config-server.md)

<details>
<summary>先修回顾与原始资料 · 分布式配置中心</summary>

**分布式配置中心（Distributed Config Center）**　集中维护多个应用的外部配置。Spring Cloud Config 可按应用名、运行环境和版本标签选取配置，客户端在启动等阶段读取并应用。

[Spring 文档 · 1](https://docs.spring.io/spring-cloud-config/reference/server/environment-repository.html)　·　[Spring 文档 · 2](https://docs.spring.io/spring-cloud-config/reference/client.html)　·　[独立练习](#try-b0611)

</details>

保留第 1 章的两个库存副本。先停止第 2 章旧目录客户端，避免端口重复。在本章目录运行 `mvn package` 及 `java -jar target/config-server-1.0.jar`。工作目录很重要，settings 路径相对于进程当前目录。本实验只发布非敏感的教学标签。

**[src/main/java/study/Config.java](src/main/java/study/Config.java)**

```java
package study;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.cloud.config.server.EnableConfigServer;

@SpringBootApplication
@EnableConfigServer
public class Config {
    public static void main(String[] args) {
        SpringApplication.run(Config.class, args);
    }
}
```
**[src/main/resources/application.properties](src/main/resources/application.properties)**

```properties
server.address=127.0.0.1
server.port=8415
spring.application.name=config-demo
spring.profiles.active=native
spring.cloud.config.server.native.search-locations=file:./settings/
```
**[settings/catalog.properties](settings/catalog.properties)**

```properties
catalog.label=central
```
**[settings/catalog-blue.properties](settings/catalog-blue.properties)**

```properties
catalog.label=blue
```

## 第一层，服务器能读到吗

先用 `curl http://127.0.0.1:8415/catalog/default` 查 propertySources，其中应出现 catalog.label 为 central。再取 `http://127.0.0.1:8415/catalog/blue`，检查环境文件与公共文件的优先顺序。native 是配置服务器的后端选择，blue 是业务客户端的环境，作用在不同进程。

## 第二层，客户端真的采用了吗

[目录应用](../02-client/README.md) 的 spring.application.name 是 catalog，spring.config.import 指向 8415。在第 2 章目录先运行第一条命令，查询 `http://127.0.0.1:8413/catalog/1`，停止后再运行第二条。

```sh
java -jar target/catalog-1.0.jar
java -jar target/catalog-1.0.jar --spring.profiles.active=blue
```

默认应为 central，第二次变为 blue。若始终是 local，先检查配置服务有没有启动，再看导入地址、应用名与 profile。optional 允许取不到配置时仍启动，这里对演示标签可接受。真正影响业务安全或正确性的配置应明确能否缺省、由谁提供和何时阻止启动。

## 独立操作

在自己的副本把 blue 改成 ocean。对比配置服务器直接查询和仍在运行的客户端。能否仅凭文件已保存就宣布发布完成？

<details>
<summary>核对</summary>

配置服务器的 native 文件源在下一次请求时可以重新读值。客户端启动时导入并注入字段，本例没有启用动态刷新，通常需要重启客户端后才采用。先观察配置源，再看实际业务请求。做一次反向改动并重启确认可回退。真实部署还应处理只读访问、版本、回滚、审计、秘密托管与多实例一致性。

</details>

[本地文件后端](https://docs.spring.io/spring-cloud-config/reference/server/environment-repository/file-system-backend.html) · [配置客户端](https://docs.spring.io/spring-cloud-config/reference/client.html)

## 分项练习

先合上示例，完成下列改写或推演，再展开核对。每次保留一份能证明结果的记录，例如测试输出、前后对照或时序图。

<a id="try-b0611"></a>

### 分布式配置中心（Distributed Config Center）

在不重新打包的情况下对比本地、default 和 blue 环境标签。如何排除只改了配置服务器但客户端未应用？

<details>
<summary>核对做法与结果</summary>

先检查配置服务 /catalog/default 与 /catalog/blue 的属性来源。以目标 profile 启动客户端，再核对实际 /catalog/1 的 label。文件已保存不代表运行中的对象自动刷新。

[回看讲解](#learn-b0611)

</details>

---

[← 上一章](../03-gateway/README.md)　·　[从零学](../../learn/README.md)　·　[专题首页](../../README.md)　·　[按词找练习](../index.md)　·　[本章自测](../quiz.md#quiz-04)　·　[下一章 →](../05-nginx/README.md)
