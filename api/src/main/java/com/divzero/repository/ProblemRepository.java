package com.divzero.repository;

import com.divzero.entity.ProblemEntity;
import java.util.List;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;

public interface ProblemRepository extends JpaRepository<ProblemEntity, String> {

    /** Problems with a position first; the rest after them, oldest first (ids start with a timestamp). */
    @Query("select p from ProblemEntity p order by p.position asc nulls last, p.id asc")
    List<ProblemEntity> findAllInListOrder();
}
