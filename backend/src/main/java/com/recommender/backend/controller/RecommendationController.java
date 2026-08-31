package com.recommender.backend.controller;

import com.recommender.backend.dto.CustomerProfileRequest;
import com.recommender.backend.dto.RecommendationResponse;
import com.recommender.backend.service.RecommendationService;
import jakarta.validation.Valid;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

/**
 * REST controller for credit card recommendations.
 *
 * <p>Endpoints:
 * <ul>
 *   <li>POST /api/recommendations — Get personalized recommendations</li>
 *   <li>GET /api/health — Backend health check</li>
 * </ul>
 */
@RestController
@RequestMapping("/api")
public class RecommendationController {

    private final RecommendationService recommendationService;

    public RecommendationController(RecommendationService recommendationService) {
        this.recommendationService = recommendationService;
    }

    /**
     * Get personalized credit card recommendations.
     *
     * @param request validated customer profile
     * @return recommendation response
     */
    @PostMapping("/recommendations")
    public ResponseEntity<RecommendationResponse> getRecommendations(
            @Valid @RequestBody CustomerProfileRequest request) {
        RecommendationResponse response = recommendationService.getRecommendations(request);
        return ResponseEntity.ok(response);
    }

    /**
     * Backend health check.
     */
    @GetMapping("/health")
    public ResponseEntity<String> healthCheck() {
        return ResponseEntity.ok("{\"status\": \"healthy\", \"service\": \"spring-boot-backend\"}");
    }
}
