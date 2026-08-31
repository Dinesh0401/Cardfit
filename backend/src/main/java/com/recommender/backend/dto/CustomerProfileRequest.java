package com.recommender.backend.dto;

import jakarta.validation.constraints.*;

/**
 * Customer profile request DTO with Bean Validation constraints.
 *
 * <p>Each field has validation annotations that enforce business rules
 * before the request reaches the service layer.
 */
public class CustomerProfileRequest {

    @NotNull(message = "Age is required")
    @Min(value = 18, message = "Minimum age is 18")
    @Max(value = 100, message = "Maximum age is 100")
    private Integer age;

    @NotNull(message = "Monthly income is required")
    @Positive(message = "Monthly income must be positive")
    private Integer monthlyIncome;

    private String employmentType = "salaried";

    @NotNull(message = "Credit score is required")
    @Min(value = 300, message = "Minimum credit score is 300")
    @Max(value = 900, message = "Maximum credit score is 900")
    private Integer creditScore;

    @NotNull(message = "Monthly spending is required")
    @PositiveOrZero(message = "Monthly spending cannot be negative")
    private Integer monthlySpending;

    @PositiveOrZero(message = "Grocery spending cannot be negative")
    private Integer grocerySpending = 0;

    @PositiveOrZero(message = "Travel spending cannot be negative")
    private Integer travelSpending = 0;

    @PositiveOrZero(message = "Dining spending cannot be negative")
    private Integer diningSpending = 0;

    @PositiveOrZero(message = "Fuel spending cannot be negative")
    private Integer fuelSpending = 0;

    @PositiveOrZero(message = "Online spending cannot be negative")
    private Integer onlineSpending = 0;

    @PositiveOrZero(message = "Existing loans cannot be negative")
    private Integer existingLoans = 0;

    private String preferredRewardType = "cashback";

    private String annualFeePreference = "low";

    @Min(value = 1, message = "Minimum top_k is 1")
    @Max(value = 10, message = "Maximum top_k is 10")
    private Integer topK = 3;

    // Getters and Setters
    public Integer getAge() { return age; }
    public void setAge(Integer age) { this.age = age; }

    public Integer getMonthlyIncome() { return monthlyIncome; }
    public void setMonthlyIncome(Integer monthlyIncome) { this.monthlyIncome = monthlyIncome; }

    public String getEmploymentType() { return employmentType; }
    public void setEmploymentType(String employmentType) { this.employmentType = employmentType; }

    public Integer getCreditScore() { return creditScore; }
    public void setCreditScore(Integer creditScore) { this.creditScore = creditScore; }

    public Integer getMonthlySpending() { return monthlySpending; }
    public void setMonthlySpending(Integer monthlySpending) { this.monthlySpending = monthlySpending; }

    public Integer getGrocerySpending() { return grocerySpending; }
    public void setGrocerySpending(Integer grocerySpending) { this.grocerySpending = grocerySpending; }

    public Integer getTravelSpending() { return travelSpending; }
    public void setTravelSpending(Integer travelSpending) { this.travelSpending = travelSpending; }

    public Integer getDiningSpending() { return diningSpending; }
    public void setDiningSpending(Integer diningSpending) { this.diningSpending = diningSpending; }

    public Integer getFuelSpending() { return fuelSpending; }
    public void setFuelSpending(Integer fuelSpending) { this.fuelSpending = fuelSpending; }

    public Integer getOnlineSpending() { return onlineSpending; }
    public void setOnlineSpending(Integer onlineSpending) { this.onlineSpending = onlineSpending; }

    public Integer getExistingLoans() { return existingLoans; }
    public void setExistingLoans(Integer existingLoans) { this.existingLoans = existingLoans; }

    public String getPreferredRewardType() { return preferredRewardType; }
    public void setPreferredRewardType(String preferredRewardType) { this.preferredRewardType = preferredRewardType; }

    public String getAnnualFeePreference() { return annualFeePreference; }
    public void setAnnualFeePreference(String annualFeePreference) { this.annualFeePreference = annualFeePreference; }

    public Integer getTopK() { return topK; }
    public void setTopK(Integer topK) { this.topK = topK; }
}
