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
