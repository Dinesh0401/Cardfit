package com.recommender.backend;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

/**
 * Credit Card Recommender Backend Application.
 *
 * <p>This Spring Boot application serves as the API gateway between
 * the React frontend and the Python ML service. It handles:
 * <ul>
 *   <li>Request validation via Bean Validation</li>
 *   <li>Communication with the Python ML service via RestTemplate</li>
 *   <li>Response transformation and error handling</li>
 *   <li>CORS configuration for frontend access</li>
 * </ul>
 *
 * <p>WHY JAVA SPRING BOOT:
 * Java Spring Boot is the enterprise standard for API gateway
 * orchestration, providing strict typing, high-concurrency request
 * handling, Bean Validation, structured exception handling, and
 * production-grade monitoring.
 *
 * <p>WHY SEPARATE FROM PYTHON:
 * Python is optimal for ML model training, vector operations, and
 * feature transformations. Java excels at enterprise API patterns,
 * concurrent request handling, and type-safe service composition.
 *
 * @author Dinesh
 */
@SpringBootApplication
public class BackendApplication {

    public static void main(String[] args) {
        SpringApplication.run(BackendApplication.class, args);
    }
}
