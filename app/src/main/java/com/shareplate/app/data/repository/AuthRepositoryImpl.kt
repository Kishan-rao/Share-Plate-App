package com.shareplate.app.data.repository

import com.google.firebase.auth.FirebaseAuth
import com.google.firebase.firestore.FirebaseFirestore
import com.shareplate.app.domain.models.Role
import com.shareplate.app.domain.models.User
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.flow
import kotlinx.coroutines.tasks.await
import javax.inject.Inject

class AuthRepositoryImpl @Inject constructor(
    private val auth: FirebaseAuth,
    private val firestore: FirebaseFirestore
) : AuthRepository {

    override suspend fun login(email: String, password: String): Flow<AuthResult<User>> = flow {
        emit(AuthResult.Loading)
        try {
            val result = auth.signInWithEmailAndPassword(email, password).await()
            val uid = result.user?.uid
            if (uid != null) {
                val document = firestore.collection("users").document(uid).get().await()
                val user = document.toObject(User::class.java)
                if (user != null) {
                    emit(AuthResult.Success(user))
                } else {
                    emit(AuthResult.Error("User record not found in database."))
                }
            } else {
                emit(AuthResult.Error("Login failed"))
            }
        } catch (e: Exception) {
            emit(AuthResult.Error(e.message ?: "An unknown error occurred"))
        }
    }

    override suspend fun register(
        email: String,
        password: String,
        name: String,
        role: String
    ): Flow<AuthResult<User>> = flow {
        emit(AuthResult.Loading)
        try {
            val result = auth.createUserWithEmailAndPassword(email, password).await()
            val uid = result.user?.uid
            if (uid != null) {
                val userRole = try {
                    Role.valueOf(role.uppercase())
                } catch (e: Exception) {
                    Role.DONOR
                }
                val newUser = User(uid = uid, email = email, role = userRole, name = name)
                firestore.collection("users").document(uid).set(newUser).await()
                emit(AuthResult.Success(newUser))
            } else {
                emit(AuthResult.Error("Registration failed"))
            }
        } catch (e: Exception) {
            emit(AuthResult.Error(e.message ?: "An unknown error occurred"))
        }
    }

    override fun logout() {
        auth.signOut()
    }

    override suspend fun getCurrentUser(): Flow<AuthResult<User?>> = flow {
        emit(AuthResult.Loading)
        try {
            val uid = auth.currentUser?.uid
            if (uid != null) {
                val document = firestore.collection("users").document(uid).get().await()
                val user = document.toObject(User::class.java)
                emit(AuthResult.Success(user))
            } else {
                emit(AuthResult.Success(null))
            }
        } catch (e: Exception) {
            emit(AuthResult.Error(e.message ?: "Failed to get current user"))
        }
    }
}
