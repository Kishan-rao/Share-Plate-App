package com.shareplate.app.data.repository

import com.shareplate.app.domain.models.User
import kotlinx.coroutines.flow.Flow

sealed class AuthResult<out T> {
    data class Success<out T>(val data: T) : AuthResult<T>()
    data class Error(val message: String) : AuthResult<Nothing>()
    object Loading : AuthResult<Nothing>()
}

interface AuthRepository {
    suspend fun login(email: String, password: String): Flow<AuthResult<User>>
    suspend fun register(email: String, password: String, name: String, role: String): Flow<AuthResult<User>>
    fun logout()
    suspend fun getCurrentUser(): Flow<AuthResult<User?>>
}
