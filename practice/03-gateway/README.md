# 03　Spring Cloud Gateway 只开放一条只读目录路径

[← 上一章](../02-client/README.md)　·　[从零学](../../learn/README.md)　·　[专题首页](../../README.md)　·　[按词找练习](../index.md)　·　[本章自测](../quiz.md#quiz-03)　·　[下一章 →](../04-config/README.md)

**验收目标**　让入口把 /api/catalog/1 转到 /catalog/1，同时拒绝未在路由表里开放的诊断地址。

**实测**　Gateway Server WebFlux。检查路径转换、响应头、上游 404、无匹配路径和方法

<details>
<summary>本章文件 · 3 份</summary>

- [pom.xml](pom.xml)
- [src/main/java/study/Gateway.java](src/main/java/study/Gateway.java)
- [src/main/resources/application.yml](src/main/resources/application.yml)

</details>

<a id="learn-b0609"></a>

**先读懂这一步**　[API 网关](../../learn/api-gateway.md)

<details>
<summary>先修回顾与原始资料 · API 网关</summary>

**API 网关（API Gateway）**　网关作为访问多个后端的统一入口，根据路径等条件匹配路由。过滤器可在转发前处理请求，也可在后端返回后处理响应。

[Spring 文档](https://docs.spring.io/spring-cloud-gateway/reference/spring-cloud-gateway-server-webflux/how-it-works.html)　·　[独立练习](#try-b0609)

</details>

按 [上一章](../02-client/README.md) 启动两个库存实例和 8413 目录服务。先直接请求目录直到成功。本章执行 `mvn package` 和 `java -jar target/gateway-1.0.jar`。入口监听 8414，配置使用 Gateway **Server WebFlux** 的属性路径。Web MVC 变体的 starter、配置前缀与执行模型要单独核对。

**[src/main/java/study/Gateway.java](src/main/java/study/Gateway.java)**

```java
package study;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

@SpringBootApplication
public class Gateway {
    public static void main(String[] args) {
        SpringApplication.run(Gateway.class, args);
    }
}
```
**[src/main/resources/application.yml](src/main/resources/application.yml)**

```yaml
server:
  address: 127.0.0.1
  port: 8414
spring:
  application:
    name: gateway
  cloud:
    gateway:
      server:
        webflux:
          routes:
            - id: catalog-read
              uri: http://127.0.0.1:8413
              predicates:
                - Path=/api/catalog/**
                - Method=GET
              filters:
                - StripPrefix=1
                - AddResponseHeader=X-Route, catalog-read
```

## 读取路由表

请求进入后，id 用于定位这条规则。Path 与 Method 两个谓词都要满足。StripPrefix=1 去掉一个路径段，即 api，剩余 /catalog/1 与目标 uri 组成上游地址。AddResponseHeader 添加本章特有的 X-Route，方便辨认请求走过哪个入口。若去掉 StripPrefix，上游会收到未配置的 /api/catalog/1，结果可能与网关找不到路由一样都是 404。

```sh
curl -i http://127.0.0.1:8414/api/catalog/1
curl -i http://127.0.0.1:8414/api/catalog/9
curl -i http://127.0.0.1:8414/api/sources
curl -i -X POST http://127.0.0.1:8414/api/catalog/1
```

第一个请求为 200，响应头包含 X-Route，正文包含 stock。第二个命中路由，但由目录返回 404。第三个路径不在规则内，最后一个方法不匹配，都不应成功。用直连 8413 对照可判断出错层。网关没有转发一个端点，并不自动让该端点无法被其他网络路径访问。此练习全部环回监听，线上还要独立处理访问边界和认证。

## 实验题

再提供一个只读前缀 /v2/catalog/**。两个前缀都要到同一个目录服务，响应头能说明采用哪条路由。禁止意外扩大匹配面。

<details>
<summary>核对</summary>

复制完整路由块，换成不同 id、Path 和 X-Route 值，保留 Method=GET 及 StripPrefix=1。分别测试已存在的书、未知书、/v2/sources 和 POST。只有两条目录 GET 路由可以匹配。路由增多时如果有宽泛匹配，先检查顺序与谓词，再追踪转发路径。

</details>

[WebFlux 依赖](https://docs.spring.io/spring-cloud-gateway/reference/spring-cloud-gateway-server-webflux/starter.html) · [配置](https://docs.spring.io/spring-cloud-gateway/reference/spring-cloud-gateway-server-webflux/configuration.html) · [StripPrefix](https://docs.spring.io/spring-cloud-gateway/reference/spring-cloud-gateway-server-webflux/gatewayfilter-factories/stripprefix-factory.html)

## 分项练习

先合上示例，完成下列改写或推演，再展开核对。每次保留一份能证明结果的记录，例如测试输出、前后对照或时序图。

<a id="try-b0609"></a>

### API 网关（API Gateway）

让 GET /api/catalog/1 通过网关，尝试访问诊断路径，再发不匹配的方法。

<details>
<summary>核对做法与结果</summary>

Path 与 Method 同时满足才匹配这条路由。StripPrefix=1 去掉 /api，原服务收到 /catalog/1。成功响应检查 X-Route。诊断路径与其他方法不能被这条规则误转发。

[回看讲解](#learn-b0609)

</details>

---

[← 上一章](../02-client/README.md)　·　[从零学](../../learn/README.md)　·　[专题首页](../../README.md)　·　[按词找练习](../index.md)　·　[本章自测](../quiz.md#quiz-03)　·　[下一章 →](../04-config/README.md)
