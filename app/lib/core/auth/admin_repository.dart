import 'package:dio/dio.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../network/api_client.dart';
import 'admin_models.dart';

class AdminRepository {
  AdminRepository(this._dio);

  final Dio _dio;

  Future<CatalogoPerfisModel> obterCatalogoPerfis() async {
    final response = await _dio.get<Map<String, dynamic>>('/api/v1/auth/perfis');
    return CatalogoPerfisModel.fromJson(response.data!);
  }

  Future<List<UsuarioAdminModel>> listarUsuarios({
    String? busca,
    String? perfil,
    bool? ativo,
  }) async {
    final response = await _dio.get<List<dynamic>>(
      '/api/v1/auth/usuarios',
      queryParameters: {
        if (busca != null && busca.trim().isNotEmpty) 'busca': busca.trim(),
        if (perfil != null && perfil.isNotEmpty) 'perfil': perfil,
        if (ativo != null) 'ativo': ativo,
      },
    );
    final data = response.data ?? const [];
    return data
        .map((e) => UsuarioAdminModel.fromJson(e as Map<String, dynamic>))
        .toList();
  }

  Future<UsuarioAdminModel> criarUsuario(Map<String, dynamic> payload) async {
    final response = await _dio.post<Map<String, dynamic>>(
      '/api/v1/auth/usuarios',
      data: payload,
    );
    return UsuarioAdminModel.fromJson(response.data!);
  }

  Future<UsuarioAdminModel> atualizarUsuario(
    String id,
    Map<String, dynamic> payload,
  ) async {
    final response = await _dio.patch<Map<String, dynamic>>(
      '/api/v1/auth/usuarios/$id',
      data: payload,
    );
    return UsuarioAdminModel.fromJson(response.data!);
  }

  Future<UsuarioAdminModel> alterarStatusUsuario(String id, bool ativo) async {
    final response = await _dio.patch<Map<String, dynamic>>(
      '/api/v1/auth/usuarios/$id/status',
      data: {'ativo': ativo},
    );
    return UsuarioAdminModel.fromJson(response.data!);
  }

  Future<void> redefinirSenhaUsuario(String id, String novaSenha) async {
    await _dio.post<void>(
      '/api/v1/auth/usuarios/$id/redefinir-senha',
      data: {'nova_senha': novaSenha},
    );
  }

  Future<void> alterarPropriaSenha({
    required String senhaAtual,
    required String novaSenha,
  }) async {
    await _dio.post<void>(
      '/api/v1/auth/alterar-senha',
      data: {
        'senha_atual': senhaAtual,
        'nova_senha': novaSenha,
      },
    );
  }

  Future<void> excluirUsuario(String id) async {
    await _dio.delete<void>('/api/v1/auth/usuarios/$id');
  }

  Future<List<AuditoriaItemModel>> listarAuditoria({
    String? acao,
    String? tabelaNome,
  }) async {
    final response = await _dio.get<List<dynamic>>(
      '/api/v1/auth/auditoria',
      queryParameters: {
        if (acao != null && acao.trim().isNotEmpty) 'acao': acao.trim(),
        if (tabelaNome != null && tabelaNome.trim().isNotEmpty)
          'tabela_nome': tabelaNome.trim(),
      },
    );
    final data = response.data ?? const [];
    return data
        .map((e) => AuditoriaItemModel.fromJson(e as Map<String, dynamic>))
        .toList();
  }
}

final adminRepositoryProvider = Provider<AdminRepository>((ref) {
  final dio = ref.watch(dioProvider);
  return AdminRepository(dio);
});
