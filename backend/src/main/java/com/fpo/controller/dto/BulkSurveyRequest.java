package com.fpo.controller.dto;

import java.util.List;

public record BulkSurveyRequest(
        List<Long> farmerIds,
        String season,
        Integer year
) {}
