package study;

import org.springframework.cloud.openfeign.FeignClient;
import org.springframework.web.bind.annotation.*;

@FeignClient(name = "stock")
public interface Stock {
    record Item(String id, int left, String source) {}

    @GetMapping("/stock/{id}")
    Item find(@PathVariable("id") int id);
}
