import os

# Use the directory where the script is located as the base directory
base_dir = os.path.dirname(os.path.abspath(__file__))

def write(path, content):
    full_path = os.path.join(base_dir, path)
    os.makedirs(os.path.dirname(full_path), exist_ok=True)
    with open(full_path, "w", encoding="utf-8") as f:
        f.write(content.strip() + "\n")

write("app/src/main/java/com/shareplate/app/domain/models/User.kt", """
package com.shareplate.app.domain.models

enum class Role {
    DONOR, RECEIVER, TRANSPORTER, ADMIN
}

data class User(
    val uid: String = "",
    val email: String = "",
    val role: Role = Role.DONOR,
    val name: String = ""
)
""")

write("app/src/main/java/com/shareplate/app/data/repository/AuthRepository.kt", """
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
""")

write("app/src/main/java/com/shareplate/app/data/repository/AuthRepositoryImpl.kt", """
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
""")

write("app/src/main/java/com/shareplate/app/di/AppModule.kt", """
package com.shareplate.app.di

import com.google.firebase.auth.FirebaseAuth
import com.google.firebase.auth.ktx.auth
import com.google.firebase.firestore.FirebaseFirestore
import com.google.firebase.firestore.ktx.firestore
import com.google.firebase.ktx.Firebase
import com.shareplate.app.data.repository.AuthRepository
import com.shareplate.app.data.repository.AuthRepositoryImpl
import dagger.Module
import dagger.Provides
import dagger.hilt.InstallIn
import dagger.hilt.components.SingletonComponent
import javax.inject.Singleton

@Module
@InstallIn(SingletonComponent::class)
object AppModule {

    @Provides
    @Singleton
    fun provideFirebaseAuth(): FirebaseAuth = Firebase.auth

    @Provides
    @Singleton
    fun provideFirebaseFirestore(): FirebaseFirestore = Firebase.firestore

    @Provides
    @Singleton
    fun provideAuthRepository(
        auth: FirebaseAuth,
        firestore: FirebaseFirestore
    ): AuthRepository = AuthRepositoryImpl(auth, firestore)
}
""")

write("app/src/main/java/com/shareplate/app/ui_features/auth/AuthViewModel.kt", """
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
""")

write("app/src/main/java/com/shareplate/app/ui_features/auth/AuthScreens.kt", """
package com.shareplate.app.ui_features.auth

import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import androidx.hilt.navigation.compose.hiltViewModel

@Composable
fun LoginScreen(
    onNavigateToRegister: () -> Unit,
    onLoginSuccess: (String) -> Unit,
    viewModel: AuthViewModel = hiltViewModel()
) {
    var email by remember { mutableStateOf("") }
    var password by remember { mutableStateOf("") }

    val authState by viewModel.authState.collectAsState()

    // Assuming we watch authState for success to navigate

    Column(
        modifier = Modifier.fillMaxSize().padding(16.dp),
        horizontalAlignment = Alignment.CenterHorizontally,
        verticalArrangement = Arrangement.Center
    ) {
        Text("SharePlate Login", style = MaterialTheme.typography.headlineMedium)
        Spacer(modifier = Modifier.height(16.dp))
        OutlinedTextField(
            value = email,
            onValueChange = { email = it },
            label = { Text("Email") },
            modifier = Modifier.fillMaxWidth()
        )
        Spacer(modifier = Modifier.height(8.dp))
        OutlinedTextField(
            value = password,
            onValueChange = { password = it },
            label = { Text("Password") },
            modifier = Modifier.fillMaxWidth()
        )
        Spacer(modifier = Modifier.height(16.dp))
        Button(
            onClick = { viewModel.login(email, password) },
            modifier = Modifier.fillMaxWidth()
        ) {
            Text("Login")
        }
        TextButton(onClick = onNavigateToRegister) {
            Text("Don't have an account? Register")
        }
    }
}

@Composable
fun RegisterScreen(
    onNavigateToLogin: () -> Unit,
    onRegisterSuccess: (String) -> Unit,
    viewModel: AuthViewModel = hiltViewModel()
) {
    var email by remember { mutableStateOf("") }
    var password by remember { mutableStateOf("") }
    var name by remember { mutableStateOf("") }
    var role by remember { mutableStateOf("DONOR") }

    Column(
        modifier = Modifier.fillMaxSize().padding(16.dp),
        horizontalAlignment = Alignment.CenterHorizontally,
        verticalArrangement = Arrangement.Center
    ) {
        Text("SharePlate Register", style = MaterialTheme.typography.headlineMedium)
        Spacer(modifier = Modifier.height(16.dp))
        OutlinedTextField(
            value = name,
            onValueChange = { name = it },
            label = { Text("Name / Organization") },
            modifier = Modifier.fillMaxWidth()
        )
        Spacer(modifier = Modifier.height(8.dp))
        OutlinedTextField(
            value = email,
            onValueChange = { email = it },
            label = { Text("Email") },
            modifier = Modifier.fillMaxWidth()
        )
        Spacer(modifier = Modifier.height(8.dp))
        OutlinedTextField(
            value = password,
            onValueChange = { password = it },
            label = { Text("Password") },
            modifier = Modifier.fillMaxWidth()
        )
        Spacer(modifier = Modifier.height(8.dp))
        // Simple role selection for scaffolding structure
        OutlinedTextField(
            value = role,
            onValueChange = { role = it },
            label = { Text("Role (DONOR, RECEIVER, TRANSPORTER)") },
            modifier = Modifier.fillMaxWidth()
        )
        Spacer(modifier = Modifier.height(16.dp))
        Button(
            onClick = { viewModel.register(email, password, name, role) },
            modifier = Modifier.fillMaxWidth()
        ) {
            Text("Register")
        }
        TextButton(onClick = onNavigateToLogin) {
            Text("Already have an account? Login")
        }
    }
}
""")

write("app/src/main/java/com/shareplate/app/ui_features/navigation/NavGraph.kt", """
package com.shareplate.app.ui_features.navigation

import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.material3.Text
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.hilt.navigation.compose.hiltViewModel
import androidx.navigation.NavHostController
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import androidx.navigation.compose.rememberNavController
import com.shareplate.app.data.repository.AuthResult
import com.shareplate.app.domain.models.Role
import com.shareplate.app.ui_features.auth.AuthViewModel
import com.shareplate.app.ui_features.auth.LoginScreen
import com.shareplate.app.ui_features.auth.RegisterScreen

@Composable
fun AppNavigation(
    navController: NavHostController = rememberNavController(),
    authViewModel: AuthViewModel = hiltViewModel()
) {
    val authState by authViewModel.authState.collectAsState()

    // Determine target based on auth
    LaunchedEffect(authState) {
        if (authState is AuthResult.Success) {
            val user = (authState as AuthResult.Success).data
            if (user != null) {
                // Navigate based on user role
                val dest = when (user.role) {
                    Role.DONOR -> "donor_dash"
                    Role.RECEIVER -> "receiver_dash"
                    Role.TRANSPORTER -> "transport_dash"
                    Role.ADMIN -> "admin_dash"
                }
                navController.navigate(dest) {
                    popUpTo("login") { inclusive = true }
                    popUpTo("register") { inclusive = true }
                }
            } else {
                 navController.navigate("login") {
                    popUpTo(0)
                 }
            }
        }
    }

    NavHost(navController = navController, startDestination = "login") {
        composable("login") {
            LoginScreen(
                onNavigateToRegister = { navController.navigate("register") },
                onLoginSuccess = {}
            )
        }
        composable("register") {
            RegisterScreen(
                onNavigateToLogin = { navController.navigate("login") },
                onRegisterSuccess = {}
            )
        }
        composable("donor_dash") { RoleDashboard("Donor Dashboard") }
        composable("receiver_dash") { RoleDashboard("Receiver Dashboard") }
        composable("transport_dash") { RoleDashboard("Transporter Dashboard") }
        composable("admin_dash") { RoleDashboard("Admin Dashboard") }
    }
}

@Composable
fun RoleDashboard(title: String) {
    Box(modifier = Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
        Text(text = title)
    }
}
""")

write("app/src/main/java/com/shareplate/app/MainActivity.kt", """
package com.shareplate.app

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.ui.Modifier
import com.shareplate.app.ui_features.navigation.AppNavigation
import dagger.hilt.android.AndroidEntryPoint

@AndroidEntryPoint
class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent {
            MaterialTheme {
                Surface(
                    modifier = Modifier.fillMaxSize(),
                    color = MaterialTheme.colorScheme.background
                ) {
                    AppNavigation()
                }
            }
        }
    }
}
""")
print("Done writing logic files")
