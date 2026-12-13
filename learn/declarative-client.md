# 声明式 HTTP 客户端怎样把 stock.find(2) 变成一次远程 GET

[专题首页](../README.md)　·　[从头学](README.md)　·　[配套实作](../practice/02-client/README.md)　·　[独立练习](../practice/02-client/README.md#try-b0610)

**第一次读代码**　[基础课](basics/README.md)　·　[术语和符号](basics/symbols.md)　·　[Java 从文件、类、方法到对象](basics/java.md)　·　[Java 集合、泛型、异常与接口](basics/java-values.md)　·　[包名、类路径、JAR 和 Maven](basics/maven.md)　·　[配置文件、缩进、环境变量与占位符](basics/config.md)

**需要时回看**　[Java 微服务框架](java-microservices.md)　·　[服务发现](service-discovery.md)

一个没有方法体的 Java 接口，居然能查到另一进程里的库存。这个方法究竟是谁实现的？回想手写 Java 客户端时，需要拼地址、选请求方法、执行网络收发、把正文转回数据。声明式客户端让你把其中的调用约定写在接口上，由框架提供执行这些步骤的实现。

## 先从最短的四行声明读起

打开 `practice/02-client/src/main/java/study/Stock.java`。下面保留接口主体，import 看原文件。

```java
@FeignClient(name = "stock")
public interface Stock {
    record Item(String id, int left, String source) {}

    @GetMapping("/stock/{id}")
    Item find(@PathVariable("id") int id);
}
```

`interface` 定义一份约定。find 声明到分号就结束，没有实际执行体。Item 是本次预期读到的数据结构，id 和 source 是文字，left 是整数。`@GetMapping` 指定要发出的 HTTP 方法和路径，`@PathVariable("id")` 将这个参数填入路径的 {id}。类上方的 @FeignClient 选择客户端名称 stock，本例没有提供固定 url。

再看 Catalog.java 的 @EnableFeignClients。启动时框架查找这样的接口并提供可注入的实现，常称为代理。构造器的 Stock stock 就由容器传入。调用方使用接口上的方法，实际运行时会发出 HTTP 请求。注解表达了**要发什么**，发送动作仍发生在具体调用时。

## 顺着数字 2 从浏览器走到另一个进程

按配套实作启动 A、B 与目录。在浏览器打开 `http://127.0.0.1:8413/catalog/2`。

| 位置 | 这一刻发生的事 |
| --- | --- |
| Catalog.view | MVC 把地址中的文字 "2" 转成整数 2 |
| stock.find(2) | 客户端按接口把 2 写入 /stock/2 |
| 选择目标 | 从 stock 对应的地址中选择一个实例 |
| Node.js 库存 | 按路径中的文字 '2' 查 Map，得到 0 |
| HTTP 响应 | 正文含 `{"id":"2","left":0,"source":"A"}` 或来源 B |
| Item 与最终输出 | 客户端把 JSON 还原为 Item，目录将它作为 stock 字段返回 |

注意相同的 @GetMapping 在这里出现两次。Catalog 中用它登记**接收**请求的入口，Stock 接口中用它描述**发出**的请求。看它附在哪个类型上，才能判断调用方向。

## 方法看起来很短，失败仍然来自网络

在目录请求 /catalog/9，库存返回 404。OpenFeign 的默认错误处理会把这类响应转成可捕获的异常。本项目先处理较具体的 FeignException.NotFound，转成 error 为 missing 的 404，再处理更宽泛的 FeignException，返回 503 与 unavailable。直连两个库存都停掉时可以观察后一类结果。测完恢复两个服务。超时、连接拒绝、响应不符合约定的排查方向并不相同。

本例中配置的 connectTimeout 和 readTimeout 给不同的等待步骤设限制。不能因为写成 `stock.find(id)` 就把它当成内存里的 getter。比如列表中有 100 本书，每本执行一次远程调用，实际就是 100 次请求。先考虑是否能提供成批查询。

<details>
<summary>动手　将 Stock 接口的路径暂时改为 /inventory/{id}，为什么书号 1 也会得到 404？</summary>

在副本中只改接口、重新打包启动目录。库存程序只认识 /stock/1，所以 /inventory/1 不能匹配。目录这版把上游 404 都简化成 missing，很容易掩盖路径写错。分别直连两条地址，从请求方法和真实路径验证原因，再恢复原声明。要区分错误来源，需要更明确的接口错误约定和可追踪日志。

</details>

[Spring Cloud OpenFeign](https://docs.spring.io/spring-cloud-openfeign/reference/spring-cloud-openfeign.html)　·　[Spring Framework 的 HTTP 服务接口](https://docs.spring.io/spring-framework/reference/integration/rest-clients.html)

## 换个情况，自己判断

声明式客户端中 find 的参数绑定到 /stock/{id}，方法声明 GET。调用 find(7) 时，哪一步真正发生在运行期间？

- **A**　通过代理发出 GET /stock/7
- **B**　Java 编译器预先把 7 号书的库存写进类文件
- **C**　客户端只能发给名叫 find 的网址

<details>
<summary>选好了，再看每种说法的理由</summary>

**选 A。** 接口声明请求约定，代理执行它。看起来像普通方法调用，仍会遇到网络等待和远端错误。

**如果你选了 B**　库存可以运行时才发生变化，编译阶段无法把远端答复确定下来。

**如果你选了 C**　网址取自路径映射。方法名主要供 Java 调用方使用。

</details>

---

**继续动手**　[Spring Cloud 按服务名找到两个库存副本](../practice/02-client/README.md)　·　[独立完成一道变式](../practice/02-client/README.md#try-b0610)

**原始资料**　[Spring 文档 · 1](https://docs.spring.io/spring-framework/reference/integration/rest-clients.html)　·　[Spring 文档 · 2](https://docs.spring.io/spring-cloud-openfeign/reference/)

[← 服务发现](service-discovery.md)　·　[专题目录](README.md)　·　[API 网关 →](api-gateway.md)
