package com.fpo.repository;

import com.fpo.model.ProcurementOrder;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

@Repository
public interface ProcurementOrderRepository extends JpaRepository<ProcurementOrder, Long> {
    java.util.List<ProcurementOrder> findByFpoId(Long fpoId);
}