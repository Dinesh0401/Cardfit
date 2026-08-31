package com.recommender.backend.client;

import com.recommender.backend.dto.RecommendationResponse;
import com.recommender.backend.exception.MlServiceUnavailableException;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.web.client.RestTemplateBuilder;
import org.springframework.http.*;
import org.springframework.stereotype.Component;
import org.springframework.web.client.ResourceAccessException;
import org.springframework.web.client.RestTemplate;

import java.time.Duration;
import java.util.Map;

/**
 * HTTP client for communicating with the Python ML service.
 *
 * <p>Configured with timeouts to prevent hanging connections:
 * <ul>
 *   <li>Connection timeout: 3 seconds</li>
 *   <li>Read timeout: 8 seconds (ML inference may take time)</li>
 * </ul>
 */
@Component
public class MlServiceClient {

    private final RestTemplate restTemplate;
    private final String mlServiceUrl;

    public MlServiceClient(
            RestTemplateBuilder builder,
            @Value("${ml.service.url:http://localhost:8000}") String mlServiceUrl) {
        this.restTemplate = builder
                .setConnectTimeout(Duration.ofSeconds(3))
                .setReadTimeout(Duration.ofSeconds(8))
                .build();
        this.mlServiceUrl = mlServiceUrl;
    }

    /**
     * Call the Python ML service /recommend endpoint.
     *
     * @param requestBody the customer profile as a Map
     * @return RecommendationResponse from the ML service
     * @throws MlServiceUnavailableException if the ML service is unreachable
     */
    public RecommendationResponse getRecommendations(Map<String, Object> requestBody) {
        String url = mlServiceUrl + "/recommend";

        HttpHeaders headers = new HttpHeaders();
        headers.setContentType(MediaType.APPLICATION_JSON);

        HttpEntity<Map<String, Object>> entity = new HttpEntity<>(requestBody, headers);

        try {
            ResponseEntity<RecommendationResponse> response = restTemplate.exchange(
                    url,
                    HttpMethod.POST,
                    entity,
                    RecommendationResponse.class
            );

            if (response.getBody() == null) {
                throw new MlServiceUnavailableException("Empty response from ML service");
            }

            return response.getBody();

        } catch (ResourceAccessException e) {
            throw new MlServiceUnavailableException(
                    "ML service unavailable at " + mlServiceUrl + ": " + e.getMessage()
            );
        }
    }

    /**
     * Health check for the ML service.
     *
     * @return true if the ML service is healthy
     */
    public boolean isHealthy() {
        try {
            ResponseEntity<String> response = restTemplate.getForEntity(
                    mlServiceUrl + "/health", String.class
            );
            return response.getStatusCode().is2xxSuccessful();
        } catch (Exception e) {
            return false;
        }
    }
}
