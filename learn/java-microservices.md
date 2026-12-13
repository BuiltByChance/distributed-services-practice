# Java 微服务框架替一次远程查询准备了什么

[专题首页](../README.md)　·　[从头学](README.md)　·　[配套实作](../practice/02-client/README.md)　·　[独立练习](../practice/02-client/README.md#try-b0606)

**第一次读代码**　[基础课](basics/README.md)　·　[术语和符号](basics/symbols.md)　·　[Java 从文件、类、方法到对象](basics/java.md)　·　[Java 集合、泛型、异常与接口](basics/java-values.md)　·　[包名、类路径、JAR 和 Maven](basics/maven.md)　·　[配置文件、缩进、环境变量与占位符](basics/config.md)

**需要时回看**　[微服务架构](microservices.md)　·　[Spring Boot](https://github.com/BuiltByChance/java-spring-practice/blob/main/learn/spring-boot.md)

目录程序准备调用库存程序。之前 Python 用 urlopen 可以发请求，Java 同样可以单独完成。从一份只有 JDK 的文件出发，先看看没有其他框架时你必须亲手写什么。然后再对照配套的 Spring Boot 和 Spring Cloud。

## 先用 Java 直接查询 Node 库存

用 Node.js 24 在 `practice/01-stock` 启动 `node stock.mjs 8411 A`。另开一个终端，在新的练习目录建立 `Query.java`。使用 JDK 17，依次运行 `javac -encoding UTF-8 Query.java` 和 `java -cp . Query`。

```java
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.time.Duration;

public class Query {
    public static void main(String[] args) throws Exception {
        HttpClient client = HttpClient.newBuilder()
            .connectTimeout(Duration.ofSeconds(1)).build();

        for (String id : new String[]{"1", "2", "9"}) {
            URI address = URI.create("http://127.0.0.1:8411/stock/" + id);
            HttpRequest request = HttpRequest.newBuilder(address)
                .timeout(Duration.ofSeconds(2)).GET().build();
            HttpResponse<String> response =
                client.send(request, HttpResponse.BodyHandlers.ofString());
            System.out.println(response.statusCode() + " " + response.body());
        }
    }
}
```

第一行 newBuilder 给你一个逐步设置选项的对象。点号串起来，每一步补一个条件，最后 build 得到能使用的客户端。connectTimeout 指需要建立新连接时的等待限制。Duration.ofSeconds 明确数值单位为秒。循环外只创建一个客户端，方便重复使用。

for 遍历三个事先给定的书号。URI 表示目标资源地址。HttpRequest 描述一次要发出的请求，这里指定 GET 和请求的超时。`client.send` 真正发出并等待回答。`HttpResponse<String>` 的尖括号说明我们把正文处理成字符串，`ofString()` 决定用对应处理器来读取。状态码与正文是两件事。最后的 9 号会得到 404 和错误正文，仍然可以读 response。若库存进程没有开启，可能在 send 处直接进入异常路径，根本收不到这个 HTTP 状态。

这个入门版把失败交给 main 的 `throws Exception`，只适合观察异常。若已对外提供接口，就要决定未找到、不可用和格式错误如何分别反馈。

## 如果明天地址增加到十个

先看当下有多少信息写死了。8411 是唯一地址，我们不知道第二个实例在哪里，返回的是整段文字，没将它变成有字段的对象，出现故障也没有稳定地转成对外结果。每个业务类照抄一遍会使改地址、调整时间和维护错误规则变得困难。

配套 `practice/02-client` 用一组分工明确的组件。

| 要解决的事 | 代码位置 | 实际作用 |
| --- | --- | --- |
| 把目录本身变成可访问的服务 | Catalog.java 中的 Spring Boot 与 MVC | 启动本地 8413 的应用，接收 /catalog/1 |
| 按逻辑名称查询可用地址清单 | DiscoveryClient 与 application.properties | 取得为 stock 登记的两个地址，是否健康另行判断 |
| 选其中一个 | LoadBalancer | 将一次请求分配到一个实例 |
| 将接口方法转成 HTTP 请求 | Stock.java 上的 OpenFeign 声明 | 根据路径和参数构造调用，响应映射成 Item |
| 决定如何向读者交代失败 | Catalog.view 的 catch | 书号未知与服务出错采用不同结果 |

Java 微服务框架不是一个固定产品名。这一组工具给远程协作提供结构。是否要拆成两个服务、谁拥有数据、怎样处理重复请求仍要由你的应用决定。做这个练习前，可以先读 Java、Spring Boot 和依赖注入的小课。

<details>
<summary>不用框架也能处理 404 吗？把错误只显示成「无此书」</summary>

在 println 前加 `if (response.statusCode() == 404) { System.out.println("无此书"); continue; }`。continue 跳过本轮剩下的语句，进入下一项。停止 A 后出现的连接错误不应被写成「无此书」。先拿到明确的状态，才有依据作这个判断。

</details>

[JDK 17 HttpClient](https://docs.oracle.com/en/java/javase/17/docs/api/java.net.http/java/net/http/HttpClient.html)　·　[HttpRequest.Builder](https://docs.oracle.com/en/java/javase/17/docs/api/java.net.http/java/net/http/HttpRequest.Builder.html)

## 换个情况，自己判断

运行本课原生 JDK HttpClient 示例，查 9 号书收到 404，另一次停了服务却在 send 处抛异常。如何区分？

- **A**　两种情况都只能靠更换 Java 框架解决
- **B**　两种情况都证明书号不存在
- **C**　前者有 HTTP 答复，后者可能没有

<details>
<summary>选好了，再看每种说法的理由</summary>

**选 C。** 404 有状态和可读的响应正文。连接异常发生时可能根本没有收到响应，要分开处理。

**如果你选了 A**　更换客户端工具不会使未启动的服务恢复，也不会新增缺失的书目。

**如果你选了 B**　服务停了时，服务器连判断书号的机会都没有。

</details>

---

**继续动手**　[Spring Cloud 按服务名找到两个库存副本](../practice/02-client/README.md)　·　[独立完成一道变式](../practice/02-client/README.md#try-b0606)

**原始资料**　[spring.io](https://spring.io/microservices/)　·　[Microsoft Learn](https://learn.microsoft.com/en-us/azure/architecture/guide/architecture-styles/microservices)

[← 服务降级](degradation.md)　·　[专题目录](README.md)　·　[Spring Cloud →](spring-cloud.md)
