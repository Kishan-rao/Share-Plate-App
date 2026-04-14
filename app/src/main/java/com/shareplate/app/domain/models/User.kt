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
