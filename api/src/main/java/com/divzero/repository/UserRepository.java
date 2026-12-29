package com.divzero.repository;

import com.divzero.entity.UserEntity;
import java.util.List;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;

public interface UserRepository extends JpaRepository<UserEntity, String> {

    /** At most one, except for accounts from before "Ada" and "ada" counted as the same name. */
    @Query("select u from UserEntity u where lower(u.username) = lower(:username)")
    List<UserEntity> findByUsernameInAnyCase(@Param("username") String username);
}
