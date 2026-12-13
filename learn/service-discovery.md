# 服务发现给了两个地址，为什么关掉 B 它还在清单中

[专题首页](../README.md)　·　[从头学](README.md)　·　[配套实作](../practice/02-client/README.md)　·　[独立练习](../practice/02-client/README.md#try-b0608)

**第一次读代码**　[基础课](basics/README.md)　·　[术语和符号](basics/symbols.md)　·　[Java 从文件、类、方法到对象](basics/java.md)　·　[Java 集合、泛型、异常与接口](basics/java-values.md)　·　[包名、类路径、JAR 和 Maven](basics/maven.md)　·　[配置文件、缩进、环境变量与占位符](basics/config.md)

**需要时回看**　[Spring Cloud](spring-cloud.md)

代码希望用 stock 这个名字表示库存能力。网络发送必须落在一个具体地址，例如 http://127.0.0.1:8411。**服务发现**负责从逻辑名称得到一组实例信息。清单从哪里来、多久更新、有没有结合健康状态，要看具体实现。

## 把配置表翻译成普通语言

按 Spring Cloud 一篇启动 8411、8412 的库存与 8413 的目录，暂不启动集中配置。在 `practice/02-client` 的 application.properties 中找下面两行。

```properties
spring.cloud.discovery.client.simple.instances.stock[0].uri=http://127.0.0.1:8411
spring.cloud.discovery.client.simple.instances.stock[1].uri=http://127.0.0.1:8412
```

把公共前缀暂时遮住。剩下的是 stock 这个名字，方括号里的 0 和 1 给实例编号，uri 给出地址。它相当于一张程序启动时能读到的静态表。这里使用 Spring Cloud 的 SimpleDiscoveryClient。动态注册中心可以让实例登记自己，结合续约、健康检查等机制更新清单，本例并没有引入这样的服务器。

## 看见目录服务自己所见的清单

打开 `http://127.0.0.1:8413/sources`。响应是地址列表。去 Catalog.java 找处理方法的这部分。

```java
return directory.getInstances("stock").stream()
    .map(s -> s.getUri().toString()).toList();
```

directory 是构造器拿到的 DiscoveryClient。getInstances("stock") 要一组名为 stock 的实例对象。stream 让后续能对每一项做操作，map 后面的箭头表示收到一个实例 s，取出地址并转为文字。toList 再收成一组字符串。整个方法没有访问 /stock/1，它只是整理手上这张表。

现在按 Ctrl+C 停止 B，直接访问 8412 的 /stock/1，连接不会成功。再访问 8413 的 /sources，仍然有原来的两个地址。这两个观察可以同时为真。清单中有地址，并不能作为对方能完成请求的证据。

## 不改 Java，只保留 A

在一份新的练习副本中去掉 stock[1] 那行，保留从 [0] 开始的 A。停止旧 8413，重新打包并运行新副本。先看 /sources，应只剩 8411。再连查四次 /catalog/1，source 都应为 A。恢复原来的两行并重新启动 B 和原目录。若用的是已经打过包的旧 JAR，外面修改的 src 文件还没有进入里面。

这里至少有三项决策。发现提供候选列表，负载均衡从中选一个，真正的网络请求证明该实例此刻能否回应。动态发现也会有更新延迟，不能把所有容错都寄托给清单刷新。

<details>
<summary>推理题　/sources 显示两个健康地址，但发出的请求一直只到 A，先查什么？</summary>

先直接验证两个地址都真的工作。再看调用是否使用服务名，还是接口上另写固定 url。检查选择策略、有无缓存或会话保持，以及样本是不是太少。单看 /sources 只能证明目录读到的候选，不能推断选择结果。这里的 /sources 只供本机练习，不要公开内部地址清单。

</details>

[DiscoveryClient 与 SimpleDiscoveryClient](https://docs.spring.io/spring-cloud-commons/reference/spring-cloud-commons/common-abstractions.html)　·　[客户端负载均衡](https://docs.spring.io/spring-cloud-commons/reference/spring-cloud-commons/loadbalancer.html)

## 换个情况，自己判断

stock 的候选地址由本地配置静态列出。停掉 B 后，目录的清单依然显示 B。这个现象说明什么？

- **A**　只要清单里有 B，就证明它还能完成查询
- **B**　登记地址与实际可用性可能不同
- **C**　只要 A 正常，B 就会被自动重启

<details>
<summary>选好了，再看每种说法的理由</summary>

**选 B。** 静态发现只读取地址清单。要反映运行状态，还需要更新清单或配合相应的健康检查机制。

**如果你选了 A**　地址存在无法代替一次真实的服务健康验证。

**如果你选了 C**　实例发现没有承诺替操作系统管理其他进程的生命周期。

</details>

---

**继续动手**　[Spring Cloud 按服务名找到两个库存副本](../practice/02-client/README.md)　·　[独立完成一道变式](../practice/02-client/README.md#try-b0608)

**原始资料**　[Spring 文档 · 1](https://docs.spring.io/spring-cloud-commons/reference/spring-cloud-commons/common-abstractions.html)　·　[Spring 文档 · 2](https://docs.spring.io/spring-cloud-commons/reference/spring-cloud-commons/loadbalancer.html)

[← Spring Cloud](spring-cloud.md)　·　[专题目录](README.md)　·　[声明式 HTTP 客户端 →](declarative-client.md)
