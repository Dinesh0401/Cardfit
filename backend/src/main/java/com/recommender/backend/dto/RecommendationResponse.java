package com.recommender.backend.dto;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;
import java.util.List;
import java.util.Map;

/**
 * Response DTO for recommendation results.
 */
@JsonIgnoreProperties(ignoreUnknown = true)
public class RecommendationResponse {

    private String status;
    private int eligibleCount;
    private int totalCards;
    private int topK;
    private String scoringFormula;
    private List<CardRecommendation> recommendations;
    private List<Map<String, Object>> rejectionReasons;
    private String disclaimer;
    private String message;

    // Getters and Setters
    public String getStatus() { return status; }
    public void setStatus(String status) { this.status = status; }

    public int getEligibleCount() { return eligibleCount; }
    public void setEligibleCount(int eligibleCount) { this.eligibleCount = eligibleCount; }

    public int getTotalCards() { return totalCards; }
    public void setTotalCards(int totalCards) { this.totalCards = totalCards; }

    public int getTopK() { return topK; }
    public void setTopK(int topK) { this.topK = topK; }

    public String getScoringFormula() { return scoringFormula; }
    public void setScoringFormula(String scoringFormula) { this.scoringFormula = scoringFormula; }

    public List<CardRecommendation> getRecommendations() { return recommendations; }
    public void setRecommendations(List<CardRecommendation> recommendations) { this.recommendations = recommendations; }

    public List<Map<String, Object>> getRejectionReasons() { return rejectionReasons; }
    public void setRejectionReasons(List<Map<String, Object>> rejectionReasons) { this.rejectionReasons = rejectionReasons; }

    public String getDisclaimer() { return disclaimer; }
    public void setDisclaimer(String disclaimer) { this.disclaimer = disclaimer; }

    public String getMessage() { return message; }
    public void setMessage(String message) { this.message = message; }
}
