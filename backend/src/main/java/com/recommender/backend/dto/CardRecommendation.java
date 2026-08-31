package com.recommender.backend.dto;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;
import java.util.List;
import java.util.Map;

/**
 * DTO for individual card recommendation.
 */
@JsonIgnoreProperties(ignoreUnknown = true)
public class CardRecommendation {

    private String cardName;
    private String cardId;
    private String issuer;
    private int annualFee;
    private String rewardType;
    private String eligibility;
    private double mlScore;
    private double preferenceMatch;
    private double benefitMatch;
    private double rankingScore;
    private double ragScore;
    private List<String> reasons;
    private List<String> matchedPreferences;
    private List<String> retrievedFacts;
    private List<String> tradeoffs;
    private String explanation;
    private String explanationMethod;
    private double confidence;
    private Map<String, Double> shapValues;
    private String disclaimer;

    // Getters and Setters
    public String getCardName() { return cardName; }
    public void setCardName(String cardName) { this.cardName = cardName; }

    public String getCardId() { return cardId; }
    public void setCardId(String cardId) { this.cardId = cardId; }

    public String getIssuer() { return issuer; }
    public void setIssuer(String issuer) { this.issuer = issuer; }

    public int getAnnualFee() { return annualFee; }
    public void setAnnualFee(int annualFee) { this.annualFee = annualFee; }

    public String getRewardType() { return rewardType; }
    public void setRewardType(String rewardType) { this.rewardType = rewardType; }

    public String getEligibility() { return eligibility; }
    public void setEligibility(String eligibility) { this.eligibility = eligibility; }

    public double getMlScore() { return mlScore; }
    public void setMlScore(double mlScore) { this.mlScore = mlScore; }

    public double getPreferenceMatch() { return preferenceMatch; }
    public void setPreferenceMatch(double preferenceMatch) { this.preferenceMatch = preferenceMatch; }

    public double getBenefitMatch() { return benefitMatch; }
    public void setBenefitMatch(double benefitMatch) { this.benefitMatch = benefitMatch; }

    public double getRankingScore() { return rankingScore; }
    public void setRankingScore(double rankingScore) { this.rankingScore = rankingScore; }

    public double getRagScore() { return ragScore; }
    public void setRagScore(double ragScore) { this.ragScore = ragScore; }

    public List<String> getReasons() { return reasons; }
    public void setReasons(List<String> reasons) { this.reasons = reasons; }

    public List<String> getMatchedPreferences() { return matchedPreferences; }
    public void setMatchedPreferences(List<String> matchedPreferences) { this.matchedPreferences = matchedPreferences; }

    public List<String> getRetrievedFacts() { return retrievedFacts; }
    public void setRetrievedFacts(List<String> retrievedFacts) { this.retrievedFacts = retrievedFacts; }

    public List<String> getTradeoffs() { return tradeoffs; }
    public void setTradeoffs(List<String> tradeoffs) { this.tradeoffs = tradeoffs; }

    public String getExplanation() { return explanation; }
    public void setExplanation(String explanation) { this.explanation = explanation; }

    public String getExplanationMethod() { return explanationMethod; }
    public void setExplanationMethod(String explanationMethod) { this.explanationMethod = explanationMethod; }

    public double getConfidence() { return confidence; }
    public void setConfidence(double confidence) { this.confidence = confidence; }

    public Map<String, Double> getShapValues() { return shapValues; }
    public void setShapValues(Map<String, Double> shapValues) { this.shapValues = shapValues; }

    public String getDisclaimer() { return disclaimer; }
    public void setDisclaimer(String disclaimer) { this.disclaimer = disclaimer; }
}
