# 02　Spring Cloud 按服务名找到两个库存副本

[← 上一章](../01-stock/README.md)　·　[从零学](../../learn/README.md)　·　[专题首页](../../README.md)　·　[按词找练习](../index.md)　·　[本章自测](../quiz.md#quiz-02)　·　[下一章 →](../03-gateway/README.md)

**验收目标**　沿一次远程调用说明实例列表从哪来、谁选节点、谁生成 HTTP 请求，以及哪些问题仍须业务层处理。

**实测**　Spring Boot 4.0、Spring Cloud 2025.1、OpenFeign 与 LoadBalancer。查询实例、交替调用、验证未命中

<details>
<summary>本章文件 · 4 份</summary>

- [pom.xml](pom.xml)
- [src/main/java/study/Catalog.java](src/main/java/study/Catalog.java)
- [src/main/java/study/Stock.java](src/main/java/study/Stock.java)
- [src/main/resources/application.properties](src/main/resources/application.properties)

</details>

<a id="learn-b0606"></a><a id="learn-b0607"></a>

**先读懂这一步**　[Java 微服务框架](../../learn/java-microservices.md)　·　[Spring Cloud](../../learn/spring-cloud.md)

<details>
<summary>先修回顾与原始资料 · Java 微服务框架 / Spring Cloud</summary>

**Java 微服务框架**　为 Java 服务提供启动、HTTP 接口、配置和管理等运行能力，通常借助配套组件处理跨进程通信、服务定位和故障隔离。

[spring.io](https://spring.io/microservices/)　·　[Microsoft Learn](https://learn.microsoft.com/en-us/azure/architecture/guide/architecture-styles/microservices)　·　[独立练习](#try-b0606)

**Spring Cloud**　一组建立在 Spring 生态之上的项目，为分布式应用提供配置管理、服务发现、路由等常见能力。可根据需求选择具体组件。

[spring.io](https://spring.io/projects/spring-cloud)　·　[独立练习](#try-b0607)

</details>

这一章用 Spring Boot 提供进程与 Web 入口，Spring Cloud 组合发现和客户端调用能力。先停止上一章的 Python 目录服务，保留库存 A。另开两个终端，在 [第 1 章](../01-stock/README.md) 启动以下两个副本，已经在运行的 A 不要重复启动。

```sh
node stock.mjs 8411 A
node stock.mjs 8412 B
```

每条命令占用一个终端。在本章使用 JDK 17、Maven 3.9，执行 `mvn package` 后运行 `java -jar target/catalog-1.0.jar`。本章暂不启动配置服务器，允许启动时记录一次可选配置源连接失败。首次下载依赖可能较慢。[pom.xml](pom.xml) 用匹配的 Boot 父工程和 Spring Cloud 依赖清单管理组件版本，更新时应先核对 [官方兼容表](https://github.com/spring-cloud/spring-cloud-release/wiki/Supported-Versions)。

## 先确认服务名能解析到哪里

<a id="learn-b0608"></a>

**先读懂这一步**　[服务发现](../../learn/service-discovery.md)

<details>
<summary>先修回顾与原始资料 · 服务发现</summary>

**服务发现（Service Discovery）**　把逻辑服务名解析为当前可用的候选实例地址。应用可通过服务注册表或平台提供的发现机制获取实例列表，再由负载均衡策略选择目标。

[Spring 文档 · 1](https://docs.spring.io/spring-cloud-commons/reference/spring-cloud-commons/common-abstractions.html)　·　[Spring 文档 · 2](https://docs.spring.io/spring-cloud-commons/reference/spring-cloud-commons/loadbalancer.html)　·　[独立练习](#try-b0608)

</details>

**[src/main/resources/application.properties](src/main/resources/application.properties)**

```properties
server.address=127.0.0.1
server.port=8413
spring.application.name=catalog
spring.config.import=optional:configserver:http://127.0.0.1:8415
spring.cloud.discovery.client.simple.instances.stock[0].uri=http://127.0.0.1:8411
spring.cloud.discovery.client.simple.instances.stock[1].uri=http://127.0.0.1:8412
spring.cloud.openfeign.client.config.stock.connectTimeout=1000
spring.cloud.openfeign.client.config.stock.readTimeout=1200
catalog.label=local
```

请求 `http://127.0.0.1:8413/sources`，列表里应有 8411、8412。这里使用 SimpleDiscoveryClient 的静态配置，以 stock 作为逻辑服务名。DiscoveryClient 暴露查询抽象，这份地址表没有动态注册、心跳剔除或健康判断，关掉 B 后列表仍会保留它。/sources 是为了练习提供的本机诊断入口，真实系统不应随意公开内部拓扑。

## 从接口方法生成请求

<a id="learn-b0610"></a>

**先读懂这一步**　[声明式 HTTP 客户端](../../learn/declarative-client.md)

<details>
<summary>先修回顾与原始资料 · 声明式 HTTP 客户端</summary>

**声明式 HTTP 客户端（Declarative HTTP Client）**　用接口和注解描述 HTTP 方法、路径、参数与返回类型，框架生成客户端代理，把方法调用转换为网络交互。

[Spring 文档 · 1](https://docs.spring.io/spring-framework/reference/integration/rest-clients.html)　·　[Spring 文档 · 2](https://docs.spring.io/spring-cloud-openfeign/reference/)　·　[独立练习](#try-b0610)

</details>

**[src/main/java/study/Stock.java](src/main/java/study/Stock.java)**

```java
package study;

import org.springframework.cloud.openfeign.FeignClient;
import org.springframework.web.bind.annotation.*;

@FeignClient(name = "stock")
public interface Stock {
    record Item(String id, int left, String source) {}

    @GetMapping("/stock/{id}")
    Item find(@PathVariable("id") int id);
}
```
**[src/main/java/study/Catalog.java](src/main/java/study/Catalog.java)**

```java
package study;

import feign.FeignException;
import java.util.List;
import java.util.Map;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.cloud.client.discovery.DiscoveryClient;
import org.springframework.cloud.openfeign.EnableFeignClients;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

@SpringBootApplication
@EnableFeignClients
@RestController
public class Catalog {
    public static void main(String[] args) {
        SpringApplication.run(Catalog.class, args);
    }

    private final Stock stock;
    private final DiscoveryClient directory;
    private final String label;

    public Catalog(Stock stock, DiscoveryClient directory,
                   @Value("${catalog.label}") String label) {
        this.stock = stock;
        this.directory = directory;
        this.label = label;
    }

    @GetMapping("/sources")
    public List<String> sources() {
        return directory.getInstances("stock").stream()
            .map(s -> s.getUri().toString()).toList();
    }

    @GetMapping("/catalog/{id}")
    public ResponseEntity<?> view(@PathVariable("id") int id) {
        try {
            return ResponseEntity.ok(Map.of("label",label,"stock",stock.find(id)));
        } catch (FeignException.NotFound missing) {
            return ResponseEntity.status(404).body(Map.of("error","missing"));
        } catch (FeignException failure) {
            return ResponseEntity.status(503).body(Map.of("error","unavailable"));
        }
    }
}
```

@EnableFeignClients 让容器为接口创建可注入的实现，@FeignClient 指定服务名。接口没有固定 url，客户端负载均衡器可从服务实例中选择目的地。@GetMapping 与 @PathVariable 描述方法和路径，响应 JSON 映射为 Item。服务端与客户端都要对齐 id 的类型与字段名。这里也显式设置连接与读取超时。OpenFeign 是当前练习的实现，Spring 的 HTTP Service Clients 也可通过接口描述调用。

在另一个终端多次执行 `curl -i http://127.0.0.1:8413/catalog/1`。应能观察到 source A 和 B，label 为 local。首个实例不应写死。请求 /catalog/2 得到 left 0，/catalog/9 得到 404。先有两个健康副本，再尝试停止 B 重复访问。若故障没有及时剔除，请求可能失败。地址表、负载均衡、失败重试和熔断是需要分别验证的机制。

## 独立任务

让客户端只使用 A，不改 Java 源码。然后恢复双副本。若接口注解直接设置了固定 url，实验结论会变吗？

<details>
<summary>核对</summary>

在配置中只保留第一个实例，重新打包并启动。先检查 /sources 长度为 1，再连续读 4 次 source。恢复第二条配置重做。如果接口使用固定地址，通常不再通过名称选择目标，修改发现结果未必改变请求去向。对真实网络错误还需检查超时、重试和下游幂等性。

</details>

[服务发现](https://docs.spring.io/spring-cloud-commons/reference/spring-cloud-commons/common-abstractions.html) · [OpenFeign](https://docs.spring.io/spring-cloud-openfeign/reference/spring-cloud-openfeign.html) · [HTTP 接口客户端](https://docs.spring.io/spring-framework/reference/integration/rest-clients.html)

## 分项练习

先合上示例，完成下列改写或推演，再展开核对。每次保留一份能证明结果的记录，例如测试输出、前后对照或时序图。

<a id="try-b0606"></a>

### Java 微服务框架

为 Java 目录端列一张职责表。谁负责 HTTP 入口、实例来源、选点、发包和错误翻译？

<details>
<summary>核对做法与结果</summary>

从控制器进入业务，DiscoveryClient 提供实例，客户端负载均衡组件选点，声明式客户端发请求，业务端分别翻译资源缺失与调用失败。沿一个请求找到每处配置或代码。

[回看讲解](#learn-b0606)

</details>

<a id="try-b0607"></a>

### Spring Cloud

在 Spring Cloud 客户端中先只配一个实例运行，再加入第二个实例。比较两次 /sources。

<details>
<summary>核对做法与结果</summary>

检查 Boot 与 Cloud 依赖组合和 discovery 配置，重启后核对实例 URI 数和多次 /catalog/1 的来源。发现列表有变化不代表每个实例都健康。

[回看讲解](#learn-b0607)

</details>

<a id="try-b0608"></a>

### 服务发现（Service Discovery）

保留 stock 的两个配置地址，却只启动一个库存节点。发现列表能否自动证明服务可用？

<details>
<summary>核对做法与结果</summary>

本例使用简单静态实例清单，停掉节点后它仍可出现在 /sources。记录直连和目录调用的差异。若采用动态注册中心，还需定义健康探测、过期与客户端缓存策略。

[回看讲解](#learn-b0608)

</details>

<a id="try-b0610"></a>

### 声明式 HTTP 客户端（Declarative HTTP Client）

只看 Stock 接口推导 find(2) 的实际请求，区分未知编号、连接失败、读取超时。

<details>
<summary>核对做法与结果</summary>

FeignClient 名称定位 stock，GetMapping 与 PathVariable 生成 GET /stock/2。核对目标地址、连接和读取超时分别来自哪里。返回的 left=0 应成功解析，404 与不可用分别处理。

[回看讲解](#learn-b0610)

</details>

---

[← 上一章](../01-stock/README.md)　·　[从零学](../../learn/README.md)　·　[专题首页](../../README.md)　·　[按词找练习](../index.md)　·　[本章自测](../quiz.md#quiz-02)　·　[下一章 →](../03-gateway/README.md)
