package com.recommender.backend.service;

import com.recommender.backend.client.MlServiceClient;
import com.recommender.backend.dto.CustomerProfileRequest;
import com.recommender.backend.dto.RecommendationResponse;
import org.springframework.stereotype.Service;

import java.util.HashMap;
import java.util.Map;

/**
 * Business service layer for credit card recommendations.
 *
 * <p>Transforms the validated request DTO into the format expected
 * by the Python ML service, calls the service, and processes the
 * response.
 *
 * <p>This layer is intentionally thin — ML logic belongs in the
 * Python service, not in Java.
 */
@Service
public class RecommendationService {

    private final MlServiceClient mlServiceClient;

    public RecommendationService(MlServiceClient mlServiceClient) {
        this.mlServiceClient = mlServiceClient;
    }

    /**
     * Get credit card recommendations for a customer profile.
     *
     * @param request validated customer profile
     * @return recommendation response from ML service
     */
    public RecommendationResponse getRecommendations(CustomerProfileRequest request) {
        Map<String, Object> mlRequest = buildMlRequest(request);
        return mlServiceClient.getRecommendations(mlRequest);
    }

    /**
     * Transform Spring Boot DTO to Python ML service request format.
     *
     * <p>Python uses snake_case; Java uses camelCase. This method
     * handles the naming convention translation.
     */
    private Map<String, Object> buildMlRequest(CustomerProfileRequest request) {
        Map<String, Object> body = new HashMap<>();
        body.put("age", request.getAge());
        body.put("monthly_income", request.getMonthlyIncome());
        body.put("employment_type", request.getEmploymentType());
        body.put("credit_score", request.getCreditScore());
        body.put("monthly_spending", request.getMonthlySpending());
        body.put("grocery_spending", request.getGrocerySpending());
        body.put("travel_spending", request.getTravelSpending());
        body.put("dining_spending", request.getDiningSpending());
        body.put("fuel_spending", request.getFuelSpending());
        body.put("online_spending", request.getOnlineSpending());
        body.put("existing_loans", request.getExistingLoans());
        body.put("preferred_reward_type", request.getPreferredRewardType());
        body.put("annual_fee_preference", request.getAnnualFeePreference());
        body.put("top_k", request.getTopK());
        return body;
    }
}
