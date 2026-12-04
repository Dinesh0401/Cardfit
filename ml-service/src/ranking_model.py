"""
Ranking Model — Stage 2 ML Scoring & Model Comparison
=======================================================

Trains and evaluates multiple ranking models:
1. Heuristic Popularity Baseline
2. Logistic Regression (Ridge / Sigmoid)
3. Random Forest Ranker
4. Gradient Boosting Ranker (HistGradientBoosting)

WHY MULTIPLE MODELS:
    Starting with simpler baselines establishes a performance floor.
    If a complex model cannot beat the heuristic baseline, either
    the features are uninformative or the task structure doesn't
    warrant ML complexity.

WHY RANKING INSTEAD OF CLASSIFICATION:
    Classification predicts P(click) ∈ [0,1] but users view a
    RANKED list of Top-3 cards. Ranking metrics (NDCG@K, MAP@K)
    measure ordered utility and reward placing the highest-affinity
    cards at rank 1, which is the actual business objective.

WHY CUSTOMER-LEVEL SPLIT:
    Random row-level splits leak information because the same
    customer's interactions appear in both train and test sets.
    Customer-level splits ensure the model is evaluated on
    completely unseen applicant profiles.

Author: Dinesh
"""

import os
import time
import json
import numpy as np
import pandas as pd
import joblib
from typing import Dict, List, Tuple, Optional

from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, HistGradientBoostingClassifier
from sklearn.model_selection import train_test_split

# Import from sibling modules
import sys
sys.path.insert(0, os.path.dirname(__file__))
from feature_engineering import FEATURE_COLUMNS, TARGET_COLUMN
from feature_scaling import FEATURE_SCHEMA_VERSION


# ============================================================
# Model Definitions
# ============================================================

class HeuristicBaseline:
    """
    Popularity + reward match baseline.

    Scores cards based on:
    - Global popularity (interaction rate across all customers)
    - Reward type match with customer preference

    This is NOT an ML model. It serves as the minimum performance
    bar that any ML model must beat to justify its complexity.
    """

    def __init__(self):
        self.card_popularity = {}
        self.name = "Heuristic Baseline"

    def fit(self, X: pd.DataFrame, y: pd.Series, interactions_df: pd.DataFrame = None):
        """Compute card popularity from training data."""
        if interactions_df is not None and "card_id" in interactions_df.columns:
            pop = interactions_df.groupby("card_id")[TARGET_COLUMN].mean()
            self.card_popularity = pop.to_dict()
        return self

    def predict_proba(self, X: pd.DataFrame) -> np.ndarray:
        """Score based on popularity + reward match."""
        scores = np.zeros(len(X))

        if "reward_match_score" in X.columns:
            scores += 0.4 * X["reward_match_score"].values

        if "overall_card_affinity" in X.columns:
            scores += 0.3 * X["overall_card_affinity"].values

        if "fee_affordability" in X.columns:
            scores += 0.15 * X["fee_affordability"].values

        if "income_eligibility" in X.columns:
            scores += 0.15 * X["income_eligibility"].values

        # Return as 2D array [P(0), P(1)] for compatibility
        scores = np.clip(scores, 0, 1)
        return np.column_stack([1 - scores, scores])


class RankingModelTrainer:
    """
    Trains and compares multiple ranking models.

    Models compared:
    1. HeuristicBaseline - popularity + rule-based
    2. LogisticRegression - linear model, fast training
    3. RandomForest - ensemble of decision trees
    4. HistGradientBoosting - sequential boosting with histograms

    Uses customer-level train/test split to prevent data leakage.
    """

    def __init__(self, random_seed: int = 42):
        self.seed = random_seed
        self.models = {}
        self.results = {}
        self.best_model = None
        self.best_model_name = None

    def prepare_data(
        self,
        feature_matrix: pd.DataFrame,
        test_size: float = 0.2
    ) -> Tuple[pd.DataFrame, pd.DataFrame, pd.Series, pd.Series]:
        """
        Split data by customer_id to prevent leakage.

        Args:
            feature_matrix: Complete feature matrix
            test_size: Fraction of customers for testing

        Returns:
            X_train, X_test, y_train, y_test
        """
        # Get unique customer IDs
        customer_ids = feature_matrix["customer_id"].unique()

        # Split customers (not rows)
        train_customers, test_customers = train_test_split(
            customer_ids, test_size=test_size, random_state=self.seed
        )

        train_mask = feature_matrix["customer_id"].isin(train_customers)
        test_mask = feature_matrix["customer_id"].isin(test_customers)

        train_df = feature_matrix[train_mask]
        test_df = feature_matrix[test_mask]

        X_train = train_df[FEATURE_COLUMNS]
        X_test = test_df[FEATURE_COLUMNS]
        y_train = train_df[TARGET_COLUMN]
        y_test = test_df[TARGET_COLUMN]

        print(f"Train: {len(train_customers)} customers, {len(X_train)} interactions")
        print(f"Test:  {len(test_customers)} customers, {len(X_test)} interactions")
        print(f"Train positive rate: {y_train.mean():.2%}")
        print(f"Test positive rate:  {y_test.mean():.2%}")

        # Store test_df for ranking evaluation
        self._test_df = test_df
        self._train_df = train_df

        return X_train, X_test, y_train, y_test

    def train_all_models(
        self,
        X_train: pd.DataFrame,
        y_train: pd.Series,
        train_df: pd.DataFrame = None
    ) -> Dict[str, object]:
        """
        Train all model architectures.

        Args:
            X_train: Training features
            y_train: Training labels
            train_df: Full training DataFrame (for heuristic baseline)

        Returns:
            Dictionary of trained models
        """
        if train_df is None:
            train_df = self._train_df

        print("\n" + "=" * 50)
        print("TRAINING MODELS")
        print("=" * 50)

        # Model 1: Heuristic Baseline
        print("\n[1/4] Heuristic Baseline...")
        start = time.time()
        baseline = HeuristicBaseline()
        baseline.fit(X_train, y_train, train_df)
        baseline_time = time.time() - start
        self.models["Heuristic Baseline"] = (baseline, baseline_time)
        print(f"  Trained in {baseline_time:.3f}s")

        # Model 2: Logistic Regression
        print("\n[2/4] Logistic Regression...")
        start = time.time()
        lr = LogisticRegression(
            C=1.0,
            max_iter=500,
            solver="lbfgs",
            random_state=self.seed
        )
        lr.fit(X_train, y_train)
        lr.name = "Logistic Regression"
        lr_time = time.time() - start
        self.models["Logistic Regression"] = (lr, lr_time)
        print(f"  Trained in {lr_time:.3f}s")

        # Model 3: Random Forest
        print("\n[3/4] Random Forest...")
        start = time.time()
        rf = RandomForestClassifier(
            n_estimators=200,
            max_depth=8,
            min_samples_leaf=10,
            random_state=self.seed,
            n_jobs=-1
        )
        rf.fit(X_train, y_train)
        rf.name = "Random Forest"
        rf_time = time.time() - start
        self.models["Random Forest"] = (rf, rf_time)
        print(f"  Trained in {rf_time:.3f}s")

        # Model 4: Gradient Boosting (HistGradientBoosting)
        print("\n[4/4] Gradient Boosting (HistGBDT)...")
        start = time.time()
        gb = HistGradientBoostingClassifier(
            max_depth=4,
            learning_rate=0.12,
            max_iter=300,
            min_samples_leaf=15,
            random_state=self.seed
        )
        gb.fit(X_train, y_train)
        gb.name = "Gradient Boosting"
        gb_time = time.time() - start
        self.models["Gradient Boosting"] = (gb, gb_time)
        print(f"  Trained in {gb_time:.3f}s")

        return {name: model for name, (model, _) in self.models.items()}

    def evaluate_all_models(
        self,
        X_test: pd.DataFrame,
        y_test: pd.Series,
        k: int = 3
    ) -> pd.DataFrame:
        """
        Evaluate all models using ranking metrics.

        Args:
            X_test: Test features
            y_test: Test labels
            k: Top-K for evaluation

        Returns:
            DataFrame with comparison results
        """
        from evaluation import (
            precision_at_k, recall_at_k, hit_rate_at_k,
            ndcg_at_k, map_at_k
        )
        from sklearn.metrics import roc_auc_score

        test_df = self._test_df.copy()
        results = []

        print("\n" + "=" * 50)
        print(f"EVALUATION RESULTS (K={k})")
        print("=" * 50)

        for model_name, (model, train_time) in self.models.items():
            # Get probability scores
            proba = model.predict_proba(X_test)
            if proba.ndim == 2:
                scores = proba[:, 1]
            else:
                scores = proba

            # Add scores to test_df
            test_df_eval = test_df.copy()
            test_df_eval["pred_score"] = scores

            # Compute ranking metrics per customer
            p_at_k_vals = []
            r_at_k_vals = []
            hit_vals = []
            ndcg_vals = []
            map_vals = []

            for cust_id in test_df_eval["customer_id"].unique():
                cust_data = test_df_eval[test_df_eval["customer_id"] == cust_id]

                actual_positives = list(
                    cust_data[cust_data[TARGET_COLUMN] == 1]["card_id"]
                )
                predicted_ranking = list(
                    cust_data.nlargest(k, "pred_score")["card_id"]
                )

                p_at_k_vals.append(precision_at_k(actual_positives, predicted_ranking, k))
                r_at_k_vals.append(recall_at_k(actual_positives, predicted_ranking, k))
                hit_vals.append(hit_rate_at_k(actual_positives, predicted_ranking, k))
                ndcg_vals.append(ndcg_at_k(actual_positives, predicted_ranking, k))
                map_vals.append(map_at_k(actual_positives, predicted_ranking, k))

            # ROC-AUC (classification metric for reference)
            try:
                auc = roc_auc_score(y_test, scores)
            except ValueError:
                auc = 0.0

            result = {
                "Model": model_name,
                "Customers": len(test_df_eval["customer_id"].unique()),
                "Customers Without Positives": int((test_df_eval.groupby("customer_id")[TARGET_COLUMN].sum() == 0).sum()),
                f"Precision@{k}": round(np.mean(p_at_k_vals), 4),
                f"Recall@{k}": round(np.mean(r_at_k_vals), 4),
                f"Hit Rate@{k}": round(np.mean(hit_vals), 4),
                f"NDCG@{k}": round(np.mean(ndcg_vals), 4),
                f"MAP@{k}": round(np.mean(map_vals), 4),
                "ROC-AUC": round(auc, 4),
                "Training Time": f"{train_time:.3f}s",
            }
            results.append(result)

            print(f"\n{model_name}:")
            for metric, value in result.items():
                if metric != "Model":
                    print(f"  {metric}: {value}")

        self.results = pd.DataFrame(results)
        return self.results

    def select_best_model(self, metric: str = "NDCG@3") -> Tuple[str, object]:
        """
        Select the best model based on a specified metric.

        Args:
            metric: Metric name to optimize

        Returns:
            Tuple of (model_name, model_object)
        """
        if self.results is None or len(self.results) == 0:
            raise ValueError("Models not yet evaluated. Call evaluate_all_models first.")

        best_idx = self.results[metric].astype(float).idxmax()
        best_name = self.results.loc[best_idx, "Model"]
        best_model = self.models[best_name][0]

        self.best_model = best_model
        self.best_model_name = best_name

        print(f"\n{'=' * 50}")
        print(f"BEST MODEL: {best_name}")
        print(f"Selected by: {metric} = {self.results.loc[best_idx, metric]}")
        print(f"{'=' * 50}")

        return best_name, best_model

    def save_best_model(self, model_dir: str = None) -> str:
        """
        Save the best model and metadata.

        Args:
            model_dir: Directory to save model files

        Returns:
            Path to saved model file
        """
        if self.best_model is None:
            raise ValueError("No best model selected. Call select_best_model first.")

        if model_dir is None:
            model_dir = os.path.join(os.path.dirname(__file__), "..", "models")
        os.makedirs(model_dir, exist_ok=True)

        # Save model
        model_path = os.path.join(model_dir, "best_ranking_model.pkl")
        joblib.dump(self.best_model, model_path)

        # Save metadata
        metadata = {
            "model_name": self.best_model_name,
            "model_type": type(self.best_model).__name__,
            "feature_columns": FEATURE_COLUMNS,
            "feature_schema_version": FEATURE_SCHEMA_VERSION,
            "evaluation_results": self.results.to_dict(orient="records"),
            "locked_test_results": getattr(self, "locked_test_results", None),
            "selection_note": "Experimental synthetic benchmark; not approved for serving.",
            "disclaimer": "This is an experimental model trained on synthetic data. "
                         "Metrics do not represent real-world banking performance."
        }
        metadata_path = os.path.join(model_dir, "model_metadata.json")
        with open(metadata_path, "w") as f:
            json.dump(metadata, f, indent=2, default=str)

        print(f"Model saved: {model_path}")
        print(f"Metadata saved: {metadata_path}")

        return model_path

    def get_feature_importance(self) -> pd.DataFrame:
        """
        Get feature importance from the best model.

        Uses built-in feature importance for tree models.

        Returns:
            DataFrame with feature names and importance scores
        """
        if self.best_model is None:
            raise ValueError("No best model selected.")

        if hasattr(self.best_model, "feature_importances_"):
            importances = self.best_model.feature_importances_
        else:
            print("Model does not have feature_importances_. "
                  "Using permutation importance instead.")
            return None

        importance_df = pd.DataFrame({
            "feature": FEATURE_COLUMNS,
            "importance": importances
        }).sort_values("importance", ascending=False)

        importance_df["importance_pct"] = (
            importance_df["importance"] / importance_df["importance"].sum() * 100
        ).round(2)

        return importance_df


# ============================================================
# Permutation Importance
# ============================================================

def compute_permutation_importance(
    model,
    X_test: pd.DataFrame,
    y_test: pd.Series,
    n_repeats: int = 5,
    random_state: int = 42
) -> pd.DataFrame:
    """
    Compute permutation importance for the model.

    Permutation importance measures how much model performance
    degrades when a feature is randomly shuffled. Features that
    cause the largest drop are most important.

    Args:
        model: Trained model
        X_test: Test features
        y_test: Test labels
        n_repeats: Number of permutation repeats
        random_state: Seed

    Returns:
        DataFrame with importance scores
    """
    from sklearn.inspection import permutation_importance

    result = permutation_importance(
        model, X_test, y_test,
        n_repeats=n_repeats,
        random_state=random_state,
        scoring="roc_auc"
    )

    importance_df = pd.DataFrame({
        "feature": FEATURE_COLUMNS,
        "importance_mean": result.importances_mean,
        "importance_std": result.importances_std,
    }).sort_values("importance_mean", ascending=False)

    importance_df["importance_pct"] = (
        importance_df["importance_mean"] /
        max(importance_df["importance_mean"].sum(), 1e-10) * 100
    ).round(2)

    return importance_df


# ============================================================
# Main Training Pipeline
# ============================================================

def main():
    """New synthetic experiment; independent test is never used for selection."""
    import argparse
    from pathlib import Path
    from data_pipeline import generate_customers, generate_credit_cards, generate_interactions
    from feature_engineering import build_feature_matrix

    parser = argparse.ArgumentParser()
    parser.add_argument("--customers", type=int, default=1000)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--output", default=str(Path(__file__).resolve().parents[1] / "models" / "experimental"))
    args = parser.parse_args()
    customers = generate_customers(args.customers, args.seed)
    cards = generate_credit_cards()
    interactions = generate_interactions(customers, cards, args.seed + 1)
    matrix = build_feature_matrix(customers, cards, interactions)

    train_val_ids, test_ids = train_test_split(
        customers.customer_id, test_size=.2, random_state=args.seed
    )
    train_val = matrix[matrix.customer_id.isin(train_val_ids)]
    locked_test = matrix[matrix.customer_id.isin(test_ids)]
    trainer = RankingModelTrainer(random_seed=args.seed)
    X_train, X_val, y_train, y_val = trainer.prepare_data(train_val, test_size=.25)
    trainer.train_all_models(X_train, y_train)
    validation_results = trainer.evaluate_all_models(X_val, y_val, k=3)
    best_name, best_model = trainer.select_best_model(metric="NDCG@3")

    # Evaluate only the validation-selected champion on the locked test.
    all_models = trainer.models
    validation_df = trainer._test_df
    trainer.models = {best_name: all_models[best_name]}
    trainer._test_df = locked_test
    locked_results = trainer.evaluate_all_models(
        locked_test[FEATURE_COLUMNS], locked_test[TARGET_COLUMN], k=3
    )
    trainer.models = all_models
    trainer._test_df = validation_df
    trainer.results = validation_results
    trainer.locked_test_results = locked_results.to_dict(orient="records")
    # The heuristic is a useful baseline, but its script-local class is not a portable artifact.
    if best_name != "Heuristic Baseline":
        trainer.save_best_model(args.output)
    else:
        print("Heuristic won; no learned artifact exported.")
    print("VALIDATION RESULTS")
    print(validation_results.to_string(index=False))
    print("LOCKED TEST RESULTS")
    print(locked_results.to_string(index=False))
    print("Synthetic fixture benchmark only; no production promotion.")
    return trainer


if __name__ == "__main__":
    main()
