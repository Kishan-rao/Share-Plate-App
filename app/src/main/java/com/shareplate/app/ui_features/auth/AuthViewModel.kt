package com.shareplate.app.ui_features.auth

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.shareplate.app.data.repository.AuthRepository
import com.shareplate.app.data.repository.AuthResult
import com.shareplate.app.domain.models.User
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.launch
import javax.inject.Inject

@HiltViewModel
class AuthViewModel @Inject constructor(
    private val authRepository: AuthRepository
) : ViewModel() {

    private val _authState = MutableStateFlow<AuthResult<User?>?>(null)
    val authState: StateFlow<AuthResult<User?>?> = _authState

    init {
        checkCurrentUser()
    }

    private fun checkCurrentUser() {
        viewModelScope.launch {
            authRepository.getCurrentUser().collect { result ->
                _authState.value = result
            }
        }
    }

    fun login(email: String, password: String) {
        viewModelScope.launch {
            authRepository.login(email, password).collect { result ->
                _authState.value = result
            }
        }
    }

    fun register(email: String, password: String, name: String, role: String) {
        viewModelScope.launch {
            authRepository.register(email, password, name, role).collect { result ->
                _authState.value = result
            }
        }
    }

    fun logout() {
        authRepository.logout()
        _authState.value = AuthResult.Success(null)
    }
}
