package com.fpo.repository;

import com.fpo.model.FarmerInteraction;
import java.util.List;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

@Repository
public interface FarmerInteractionRepository
        extends JpaRepository<FarmerInteraction, Long> {
    
    @org.springframework.data.jpa.repository.Query("SELECT fi FROM FarmerInteraction fi ORDER BY fi.createdAt DESC")
    List<com.fpo.model.FarmerInteraction> findRecentInteractions(org.springframework.data.domain.Pageable pageable);

    default List<com.fpo.model.FarmerInteraction> findRecentInteractions(int limit) {
        return findRecentInteractions(org.springframework.data.domain.PageRequest.of(0, limit));
    }
}
