import 'package:dio/dio.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../../core/network/api_client.dart';
import '../../domain/entities/etnia.dart';
import '../models/aldeia_model.dart';
import '../models/etnia_model.dart';
import '../models/instituicao_model.dart';
import '../models/pais_model.dart';
import '../models/pessoa_migracao_model.dart';
import '../models/terra_indigena_model.dart';

class CadastroRepository {
  CadastroRepository(this._dio);

  final Dio _dio;

  Future<List<Etnia>> listarEtnias({
    String? busca,
    String? troncoLinguistico,
  }) async {
    final response = await _dio.get<List<dynamic>>(
      '/api/v1/cadastro/etnias',
      queryParameters: {
        if (busca != null && busca.trim().isNotEmpty) 'busca': busca.trim(),
        if (troncoLinguistico != null && troncoLinguistico.trim().isNotEmpty)
          'tronco_linguistico': troncoLinguistico.trim(),
      },
    );
    final data = response.data ?? const [];
    return data
        .map((item) => EtniaModel.fromJson(item as Map<String, dynamic>))
        .toList();
  }

  Future<Etnia> criarEtnia(Map<String, dynamic> payload) async {
    final response = await _dio.post<Map<String, dynamic>>(
      '/api/v1/cadastro/etnias',
      data: payload,
    );
    return EtniaModel.fromJson(response.data!);
  }

  Future<Etnia> atualizarEtnia(String id, Map<String, dynamic> payload) async {
    final response = await _dio.patch<Map<String, dynamic>>(
      '/api/v1/cadastro/etnias/$id',
      data: payload,
    );
    return EtniaModel.fromJson(response.data!);
  }

  Future<void> excluirEtnia(String id) async {
    await _dio.delete<void>('/api/v1/cadastro/etnias/$id');
  }

  Future<List<PaisModel>> listarPaises() async {
    final response = await _dio.get<List<dynamic>>('/api/v1/cadastro/paises');
    final data = response.data ?? const [];
    return data
        .map((item) => PaisModel.fromJson(item as Map<String, dynamic>))
        .toList();
  }

  Future<List<RefResumoModel>> listarEstados({String? paisId}) async {
    final response = await _dio.get<List<dynamic>>(
      '/api/v1/cadastro/estados',
      queryParameters: {if (paisId != null) 'pais_id': paisId},
    );
    final data = response.data ?? const [];
    return data
        .map((item) => RefResumoModel.fromJson(item as Map<String, dynamic>))
        .toList();
  }

  Future<List<RefResumoModel>> listarMunicipios({String? estadoId}) async {
    final response = await _dio.get<List<dynamic>>(
      '/api/v1/cadastro/municipios',
      queryParameters: {if (estadoId != null) 'estado_id': estadoId},
    );
    final data = response.data ?? const [];
    return data
        .map((item) => RefResumoModel.fromJson(item as Map<String, dynamic>))
        .toList();
  }

  Future<List<PessoaResumoModel>> listarPessoas({String? busca}) async {
    final response = await _dio.get<List<dynamic>>(
      '/api/v1/cadastro/pessoas',
      queryParameters: {
        if (busca != null && busca.trim().isNotEmpty) 'busca': busca.trim(),
      },
    );
    final data = response.data ?? const [];
    return data
        .map((item) => PessoaResumoModel.fromJson(item as Map<String, dynamic>))
        .toList();
  }

  Future<Map<String, dynamic>> criarPessoa(Map<String, dynamic> payload) async {
    final response = await _dio.post<Map<String, dynamic>>(
      '/api/v1/cadastro/pessoas',
      data: payload,
    );
    return response.data ?? <String, dynamic>{};
  }

  // ---------------------------------------------------------------------------
  // Terras Indígenas (CRUD completo)
  // ---------------------------------------------------------------------------

  Future<List<TerraIndigenaModel>> listarTerrasIndigenas({String? busca}) async {
    final response = await _dio.get<List<dynamic>>(
      '/api/v1/cadastro/terras-indigenas',
      queryParameters: {
        if (busca != null && busca.trim().isNotEmpty) 'busca': busca.trim(),
      },
    );
    final data = response.data ?? const [];
    return data
        .map((item) => TerraIndigenaModel.fromJson(item as Map<String, dynamic>))
        .toList();
  }

  Future<TerraIndigenaModel> criarTerraIndigena(Map<String, dynamic> payload) async {
    final response = await _dio.post<Map<String, dynamic>>(
      '/api/v1/cadastro/terras-indigenas',
      data: payload,
    );
    return TerraIndigenaModel.fromJson(response.data!);
  }

  Future<TerraIndigenaModel> atualizarTerraIndigena(
    String id,
    Map<String, dynamic> payload,
  ) async {
    final response = await _dio.patch<Map<String, dynamic>>(
      '/api/v1/cadastro/terras-indigenas/$id',
      data: payload,
    );
    return TerraIndigenaModel.fromJson(response.data!);
  }

  Future<void> excluirTerraIndigena(String id) async {
    await _dio.delete<void>('/api/v1/cadastro/terras-indigenas/$id');
  }

  // ---------------------------------------------------------------------------
  // Aldeias (CRUD completo)
  // ---------------------------------------------------------------------------

  Future<List<AldeiaModel>> listarAldeias({String? busca}) async {
    final response = await _dio.get<List<dynamic>>(
      '/api/v1/cadastro/aldeias',
      queryParameters: {
        if (busca != null && busca.trim().isNotEmpty) 'busca': busca.trim(),
      },
    );
    final data = response.data ?? const [];
    return data
        .map((item) => AldeiaModel.fromJson(item as Map<String, dynamic>))
        .toList();
  }

  Future<AldeiaModel> criarAldeia(Map<String, dynamic> payload) async {
    final response = await _dio.post<Map<String, dynamic>>(
      '/api/v1/cadastro/aldeias',
      data: payload,
    );
    return AldeiaModel.fromJson(response.data!);
  }

  Future<AldeiaModel> atualizarAldeia(
    String id,
    Map<String, dynamic> payload,
  ) async {
    final response = await _dio.patch<Map<String, dynamic>>(
      '/api/v1/cadastro/aldeias/$id',
      data: payload,
    );
    return AldeiaModel.fromJson(response.data!);
  }

  Future<void> excluirAldeia(String id) async {
    await _dio.delete<void>('/api/v1/cadastro/aldeias/$id');
  }

  // ---------------------------------------------------------------------------
  // Instituições (CRUD completo — Escolas, UBS, DSEI, Polos Base, ONGs, Abrigos)
  // ---------------------------------------------------------------------------

  Future<List<InstituicaoModel>> listarInstituicoes({
    String? busca,
    String? tipo,
  }) async {
    final response = await _dio.get<List<dynamic>>(
      '/api/v1/cadastro/instituicoes',
      queryParameters: {
        if (busca != null && busca.trim().isNotEmpty) 'busca': busca.trim(),
        if (tipo != null && tipo.isNotEmpty) 'tipo': tipo,
      },
    );
    final data = response.data ?? const [];
    return data
        .map((item) => InstituicaoModel.fromJson(item as Map<String, dynamic>))
        .toList();
  }

  Future<InstituicaoModel> criarInstituicao(Map<String, dynamic> payload) async {
    final response = await _dio.post<Map<String, dynamic>>(
      '/api/v1/cadastro/instituicoes',
      data: payload,
    );
    return InstituicaoModel.fromJson(response.data!);
  }

  Future<InstituicaoModel> atualizarInstituicao(
    String id,
    Map<String, dynamic> payload,
  ) async {
    final response = await _dio.patch<Map<String, dynamic>>(
      '/api/v1/cadastro/instituicoes/$id',
      data: payload,
    );
    return InstituicaoModel.fromJson(response.data!);
  }

  Future<void> excluirInstituicao(String id) async {
    await _dio.delete<void>('/api/v1/cadastro/instituicoes/$id');
  }

  // ---------------------------------------------------------------------------
  // Migração Indígena (CRUD completo — Warao, Pemón, Aimara, Quechua etc.)
  // ---------------------------------------------------------------------------

  Future<List<PessoaMigracaoModel>> listarMigracoes({
    String? busca,
    String? situacaoMigratoria,
  }) async {
    final response = await _dio.get<List<dynamic>>(
      '/api/v1/cadastro/migracoes',
      queryParameters: {
        if (busca != null && busca.trim().isNotEmpty) 'busca': busca.trim(),
        if (situacaoMigratoria != null && situacaoMigratoria.isNotEmpty)
          'situacao_migratoria': situacaoMigratoria,
      },
    );
    final data = response.data ?? const [];
    return data
        .map((item) => PessoaMigracaoModel.fromJson(item as Map<String, dynamic>))
        .toList();
  }

  Future<PessoaMigracaoModel> criarMigracao(Map<String, dynamic> payload) async {
    final response = await _dio.post<Map<String, dynamic>>(
      '/api/v1/cadastro/migracoes',
      data: payload,
    );
    return PessoaMigracaoModel.fromJson(response.data!);
  }

  Future<PessoaMigracaoModel> atualizarMigracao(
    String id,
    Map<String, dynamic> payload,
  ) async {
    final response = await _dio.patch<Map<String, dynamic>>(
      '/api/v1/cadastro/migracoes/$id',
      data: payload,
    );
    return PessoaMigracaoModel.fromJson(response.data!);
  }

  Future<void> excluirMigracao(String id) async {
    await _dio.delete<void>('/api/v1/cadastro/migracoes/$id');
  }
}

final cadastroRepositoryProvider = Provider<CadastroRepository>((ref) {
  final dio = ref.watch(dioProvider);
  return CadastroRepository(dio);
});
