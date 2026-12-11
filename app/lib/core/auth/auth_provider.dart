import 'package:dio/dio.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../config/env.dart';

class AuthState {
  const AuthState({
    this.token,
    this.userId,
    this.userEmail,
    this.perfil,
    this.permissoes = const [],
    this.isLoading = false,
    this.error,
  });

  final String? token;
  final String? userId;
  final String? userEmail;
  final String? perfil;
  final List<String> permissoes;
  final bool isLoading;
  final String? error;

  bool get isAuthenticated => token != null && token!.isNotEmpty;

  bool hasPermission(String permissao) {
    return perfil == 'admin' || permissoes.contains(permissao);
  }

  AuthState copyWith({
    String? token,
    String? userId,
    String? userEmail,
    String? perfil,
    List<String>? permissoes,
    bool? isLoading,
    String? error,
    bool clearError = false,
  }) {
    return AuthState(
      token: token ?? this.token,
      userId: userId ?? this.userId,
      userEmail: userEmail ?? this.userEmail,
      perfil: perfil ?? this.perfil,
      permissoes: permissoes ?? this.permissoes,
      isLoading: isLoading ?? this.isLoading,
      error: clearError ? null : (error ?? this.error),
    );
  }
}

class AuthNotifier extends StateNotifier<AuthState> {
  AuthNotifier() : super(const AuthState());

  Future<bool> login({
    required String email,
    required String password,
  }) async {
    state = state.copyWith(isLoading: true, clearError: true);

    final dio = Dio(
      BaseOptions(
        baseUrl: AppEnv.apiBaseUrl,
        connectTimeout: const Duration(seconds: 15),
        receiveTimeout: const Duration(seconds: 20),
      ),
    );

    try {
      final tokenResp = await dio.post<Map<String, dynamic>>(
        '/api/v1/auth/token',
        data: {
          'username': email.trim().toLowerCase(),
          'password': password,
        },
        options: Options(contentType: Headers.formUrlEncodedContentType),
      );

      final accessToken = tokenResp.data?['access_token'] as String?;
      if (accessToken == null || accessToken.isEmpty) {
        state = state.copyWith(
          isLoading: false,
          error: 'Resposta de autenticação inválida do servidor.',
        );
        return false;
      }

      final meResp = await dio.get<Map<String, dynamic>>(
        '/api/v1/auth/me',
        options: Options(headers: {'Authorization': 'Bearer $accessToken'}),
      );
      final meData = meResp.data ?? const <String, dynamic>{};
      final permissoesRaw = meData['permissoes'] as List<dynamic>? ?? const [];

      state = AuthState(
        token: accessToken,
        userId: meData['sub'] as String?,
        userEmail: email.trim().toLowerCase(),
        perfil: meData['perfil'] as String? ?? 'leitura',
        permissoes: permissoesRaw.map((e) => e.toString()).toList(),
        isLoading: false,
      );
      return true;
    } on DioException catch (e) {
      String msg = 'Não foi possível conectar ao servidor (${AppEnv.apiBaseUrl}).';
      if (e.response?.statusCode == 401) {
        msg = 'E-mail ou senha inválidos.';
      } else if (e.response?.data is Map<String, dynamic>) {
        final detail = (e.response!.data as Map<String, dynamic>)['detail'];
        if (detail != null) msg = detail.toString();
      }
      state = state.copyWith(isLoading: false, error: msg);
      return false;
    } catch (e) {
      state = state.copyWith(
        isLoading: false,
        error: 'Erro inesperado ao autenticar: $e',
      );
      return false;
    }
  }

  void setSession({
    required String token,
    required String userEmail,
    required String perfil,
    List<String> permissoes = const [],
    String? userId,
  }) {
    state = AuthState(
      token: token,
      userId: userId,
      userEmail: userEmail,
      perfil: perfil,
      permissoes: permissoes,
    );
  }

  void signOut() {
    state = const AuthState();
  }
}

final authProvider = StateNotifierProvider<AuthNotifier, AuthState>(
  (ref) => AuthNotifier(),
);
