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
