import 'package:dio/dio.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../../core/network/api_client.dart';
import '../../domain/entities/etnia.dart';
import '../models/aldeia_model.dart';
import '../models/etnia_model.dart';
import '../models/instituicao_model.dart';
import '../models/pais_model.dart';
import '../models/pessoa_migracao_model.dart';
import '../models/pessoa_model.dart';
import '../models/terra_indigena_model.dart';

class CadastroRepository {
  CadastroRepository(this._dio);

  final Dio _dio;

  Future<List<Etnia>> listarEtnias({
    String? busca,
    String? troncoLinguistico,
    int limit = 500,
  }) async {
    final response = await _dio.get<List<dynamic>>(
      '/api/v1/cadastro/etnias',
      queryParameters: {
        'limit': limit,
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

  Future<List<PaisModel>> listarPaises({int limit = 500}) async {
    final response = await _dio.get<List<dynamic>>(
      '/api/v1/cadastro/paises',
      queryParameters: {'limit': limit},
    );
    final data = response.data ?? const [];
    return data
        .map((item) => PaisModel.fromJson(item as Map<String, dynamic>))
        .toList();
  }

  Future<List<RefResumoModel>> listarEstados({
    String? paisId,
    int limit = 500,
  }) async {
    final response = await _dio.get<List<dynamic>>(
      '/api/v1/cadastro/estados',
      queryParameters: {
        'limit': limit,
        if (paisId != null) 'pais_id': paisId,
      },
    );
    final data = response.data ?? const [];
    return data
        .map((item) => RefResumoModel.fromJson(item as Map<String, dynamic>))
        .toList();
  }

  Future<List<RefResumoModel>> listarMunicipios({
    String? estadoId,
    int limit = 1000,
  }) async {
    final response = await _dio.get<List<dynamic>>(
      '/api/v1/cadastro/municipios',
      queryParameters: {
        'limit': limit,
        if (estadoId != null) 'estado_id': estadoId,
      },
    );
    final data = response.data ?? const [];
    return data
        .map((item) => RefResumoModel.fromJson(item as Map<String, dynamic>))
        .toList();
  }

  Future<List<PessoaResumoModel>> listarPessoas({
    String? busca,
    int limit = 200,
  }) async {
    final response = await _dio.get<List<dynamic>>(
      '/api/v1/cadastro/pessoas',
      queryParameters: {
        'limit': limit,
        if (busca != null && busca.trim().isNotEmpty) 'busca': busca.trim(),
      },
    );
    final data = response.data ?? const [];
    return data
        .map((item) => PessoaResumoModel.fromJson(item as Map<String, dynamic>))
        .toList();
  }

  Future<List<PessoaModel>> listarPessoasCompletas({
    String? busca,
    String? racaCor,
  }) async {
    final response = await _dio.get<List<dynamic>>(
      '/api/v1/cadastro/pessoas',
      queryParameters: {
        if (busca != null && busca.trim().isNotEmpty) 'busca': busca.trim(),
        if (racaCor != null && racaCor.isNotEmpty) 'raca_cor': racaCor,
      },
    );
    final data = response.data ?? const [];
    return data
        .map((item) => PessoaModel.fromJson(item as Map<String, dynamic>))
        .toList();
  }

  Future<List<PessoaDuplicidadeCandidatoModel>> verificarDuplicidadePessoa(
    Map<String, dynamic> payload,
  ) async {
    final response = await _dio.post<Map<String, dynamic>>(
      '/api/v1/cadastro/pessoas/verificar-duplicidade',
      data: payload,
    );
    final candidatos =
        (response.data?['candidatos'] as List<dynamic>?) ?? const [];
    return candidatos
        .map(
          (item) => PessoaDuplicidadeCandidatoModel.fromJson(
            item as Map<String, dynamic>,
          ),
        )
        .toList();
  }

  Future<Map<String, dynamic>> criarPessoa(
    Map<String, dynamic> payload, {
    bool ignorarDuplicidade = false,
  }) async {
    final response = await _dio.post<Map<String, dynamic>>(
      '/api/v1/cadastro/pessoas',
      queryParameters: {
        if (ignorarDuplicidade) 'ignorar_duplicidade': true,
      },
      data: payload,
    );
    return response.data ?? <String, dynamic>{};
  }

  Future<PessoaModel> atualizarPessoa(
    String id,
    Map<String, dynamic> payload,
  ) async {
    final response = await _dio.patch<Map<String, dynamic>>(
      '/api/v1/cadastro/pessoas/$id',
      data: payload,
    );
    return PessoaModel.fromJson(response.data!);
  }

  Future<void> excluirPessoa(String id) async {
    await _dio.delete<void>('/api/v1/cadastro/pessoas/$id');
  }

  Future<List<ResidenciaHistoricoModel>> listarHistoricoResidencia(
    String pessoaId,
  ) async {
    final response = await _dio.get<List<dynamic>>(
      '/api/v1/cadastro/pessoas/$pessoaId/historico-residencia',
    );
    final data = response.data ?? const [];
    return data
        .map((item) => ResidenciaHistoricoModel.fromJson(item as Map<String, dynamic>))
        .toList();
  }

  Future<ResidenciaHistoricoModel> criarHistoricoResidencia(
    String pessoaId,
    Map<String, dynamic> payload,
  ) async {
    final response = await _dio.post<Map<String, dynamic>>(
      '/api/v1/cadastro/pessoas/$pessoaId/historico-residencia',
      data: payload,
    );
    return ResidenciaHistoricoModel.fromJson(response.data!);
  }

  Future<void> excluirHistoricoResidencia(
    String pessoaId,
    String historicoId,
  ) async {
    await _dio.delete<void>(
      '/api/v1/cadastro/pessoas/$pessoaId/historico-residencia/$historicoId',
    );
  }

  Future<CsvImportResumoModel> importarPessoasCsv({
    required String conteudoCsv,
    String nomeArquivo = 'pessoas.csv',
    bool simular = false,
    bool ignorarDuplicados = true,
  }) async {
    final formData = FormData.fromMap({
      'arquivo': MultipartFile.fromString(
        conteudoCsv,
        filename: nomeArquivo,
      ),
    });
    final response = await _dio.post<Map<String, dynamic>>(
      '/api/v1/cadastro/pessoas/importar-csv',
      queryParameters: {
        'simular': simular,
        'ignorar_duplicados': ignorarDuplicados,
      },
      data: formData,
    );
    return CsvImportResumoModel.fromJson(response.data!);
  }

  // ---------------------------------------------------------------------------
  // Terras Indígenas (CRUD completo)
  // ---------------------------------------------------------------------------

  Future<List<TerraIndigenaModel>> listarTerrasIndigenas({
    String? busca,
    int limit = 500,
  }) async {
    final response = await _dio.get<List<dynamic>>(
      '/api/v1/cadastro/terras-indigenas',
      queryParameters: {
        'limit': limit,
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

  Future<List<AldeiaModel>> listarAldeias({
    String? busca,
    int limit = 500,
  }) async {
    final response = await _dio.get<List<dynamic>>(
      '/api/v1/cadastro/aldeias',
      queryParameters: {
        'limit': limit,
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
