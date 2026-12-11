// ignore: deprecated_member_use
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../../../core/auth/auth_provider.dart';
import '../../../../core/utils/date_br.dart';
import '../../data/models/instituicao_model.dart';
import '../../data/models/pais_model.dart';
import '../../data/models/pessoa_migracao_model.dart';
import '../../data/repositories/cadastro_repository.dart';

class MigracoesPage extends ConsumerStatefulWidget {
  const MigracoesPage({super.key});

  @override
  ConsumerState<MigracoesPage> createState() => _MigracoesPageState();
}

class _MigracoesPageState extends ConsumerState<MigracoesPage> {
  String _busca = '';
  String? _situacaoFiltro;
  bool _carregando = true;
  String? _erro;
  List<PessoaMigracaoModel> _itens = const [];
  List<PessoaResumoModel> _pessoas = const [];
  List<PaisModel> _paises = const [];
  List<InstituicaoModel> _instituicoes = const [];

  static const _situacoes = <MapEntry<String, String>>[
    MapEntry('SOLICITANTE_REFUGIO', 'Solicitante de Refúgio'),
    MapEntry('REFUGIADO', 'Refugiado(a)'),
    MapEntry('RESIDENCIA_TEMPORARIA', 'Residência Temporária'),
    MapEntry('RESIDENCIA_PERMANENTE', 'Residência Permanente'),
    MapEntry('INDOCUMENTADO', 'Indocumentado'),
    MapEntry('OUTRA', 'Outra'),
  ];

  static const _documentos = <MapEntry<String, String>>[
    MapEntry('CRNM', 'CRNM (Carteira de Registro Nacional Migratório)'),
    MapEntry('PROTOCOLO_REFUGIO', 'Protocolo de Refúgio'),
    MapEntry('PASSAPORTE', 'Passaporte'),
    MapEntry('CEDULA_IDENTIDADE', 'Cédula de Identidade do País de Origem'),
    MapEntry('SEM_DOCUMENTO', 'Sem Documento'),
    MapEntry('OUTRO', 'Outro'),
  ];

  String _labelSituacao(String? s) {
    if (s == null) return 'Não informada';
    return _situacoes.firstWhere(
      (e) => e.key == s,
      orElse: () => MapEntry(s, s),
    ).value;
  }

  @override
  void initState() {
    super.initState();
    _carregarTudo();
  }

  Future<void> _carregarTudo() async {
    setState(() {
      _carregando = true;
      _erro = null;
    });
    try {
      final repo = ref.read(cadastroRepositoryProvider);
      final results = await Future.wait([
        repo.listarMigracoes(busca: _busca, situacaoMigratoria: _situacaoFiltro),
        repo.listarPessoas(),
        repo.listarPaises(),
        repo.listarInstituicoes(),
      ]);
      if (!mounted) return;
      setState(() {
        _itens = results[0] as List<PessoaMigracaoModel>;
        _pessoas = results[1] as List<PessoaResumoModel>;
        _paises = results[2] as List<PaisModel>;
        _instituicoes = results[3] as List<InstituicaoModel>;
        _carregando = false;
      });
    } catch (e) {
      if (!mounted) return;
      setState(() {
        _erro = e.toString();
        _carregando = false;
      });
    }
  }

  Future<void> _selecionarDataBr(
    BuildContext ctx,
    TextEditingController ctrl,
  ) async {
    final inicial = DateBr.parse(ctrl.text) ?? DateTime.now();
    final escolhida = await showDatePicker(
      context: ctx,
      initialDate: inicial,
      firstDate: DateTime(1950),
      lastDate: DateTime(2100),
    );
    if (escolhida != null) {
      ctrl.text = DateBr.formatar(escolhida);
    }
  }

  Future<void> _abrirFormulario({PessoaMigracaoModel? existente}) async {
    final repo = ref.read(cadastroRepositoryProvider);
    // Recarrega pessoas, países e instituições para refletir cadastros recentes
    try {
      final atualizados = await Future.wait([
        repo.listarPessoas(),
        repo.listarPaises(),
        repo.listarInstituicoes(),
      ]);
      if (mounted) {
        setState(() {
          _pessoas = atualizados[0] as List<PessoaResumoModel>;
          _paises = atualizados[1] as List<PaisModel>;
          _instituicoes = atualizados[2] as List<InstituicaoModel>;
        });
      }
    } catch (_) {}

    if (!mounted) return;

    if (existente == null && _pessoas.isEmpty) {
      final irParaCadastro = await showDialog<bool>(
        context: context,
        builder: (ctx) => AlertDialog(
          title: const Text('Nenhuma Pessoa Cadastrada'),
          content: const Text(
            'Para criar um registro de Migração Indígena, é necessário cadastrar '
            'primeiro a pessoa no módulo "Pessoas". Deseja ir para o cadastro de pessoa agora?',
          ),
          actions: [
            TextButton(
              onPressed: () => Navigator.of(ctx).pop(false),
              child: const Text('Agora não'),
            ),
            FilledButton.icon(
              onPressed: () => Navigator.of(ctx).pop(true),
              icon: const Icon(Icons.person_add_outlined),
              label: const Text('Cadastrar Pessoa'),
            ),
          ],
        ),
      );
      if (irParaCadastro == true && mounted) {
        await context.push('/cadastro/pessoas/novo');
        await _carregarTudo();
      }
      return;
    }

    final formKey = GlobalKey<FormState>();
    String? pessoaId =
        existente?.pessoaId ?? (_pessoas.isNotEmpty ? _pessoas.first.id : null);
    String? paisOrigemId =
        existente?.paisOrigemId ?? (_paises.isNotEmpty ? _paises.first.id : null);
    String? situacao = existente?.situacaoMigratoria;
    String? docTipo = existente?.documentoTipo;
    String? abrigoId = existente?.instituicaoAcolhimentoId;
    bool acnurOim = existente?.acompanhamentoAcnurOim ?? false;

    final cidadeCtrl = TextEditingController(text: existente?.cidadeOrigem ?? '');
    final dataEntradaCtrl = TextEditingController(text: DateBr.isoParaBr(existente?.dataEntrada));
    final pontoEntradaCtrl = TextEditingController(text: existente?.pontoEntrada ?? '');
    final docNumeroCtrl = TextEditingController(text: existente?.documentoNumero ?? '');
    final docValidadeCtrl =
        TextEditingController(text: DateBr.isoParaBr(existente?.documentoValidade));
    final dataAcolhimentoCtrl =
        TextEditingController(text: DateBr.isoParaBr(existente?.dataAcolhimento));
    final obsCtrl = TextEditingController(text: existente?.observacoes ?? '');

    final salvou = await showDialog<bool>(
      context: context,
      builder: (ctx) => StatefulBuilder(
        builder: (ctx, setDialogState) => AlertDialog(
          title: Text(
            existente == null ? 'Novo Registro de Migração' : 'Editar Registro de Migração',
          ),
          content: SizedBox(
            width: 580,
            child: Form(
              key: formKey,
              child: SingleChildScrollView(
                child: Column(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    DropdownButtonFormField<String?>(
                      initialValue: _pessoas.any((p) => p.id == pessoaId) ? pessoaId : null,
                      isExpanded: true,
                      decoration: const InputDecoration(labelText: 'Pessoa Indígena *'),
                      items: _pessoas
                          .map(
                            (p) => DropdownMenuItem<String?>(
                              value: p.id,
                              child: Text(p.nomeExibicao, overflow: TextOverflow.ellipsis),
                            ),
                          )
                          .toList(),
                      onChanged: existente != null
                          ? null
                          : (v) => setDialogState(() => pessoaId = v),
                      validator: (v) => v == null ? 'Selecione uma pessoa' : null,
                    ),
                    const SizedBox(height: 10),
                    DropdownButtonFormField<String?>(
                      initialValue: _paises.any((p) => p.id == paisOrigemId) ? paisOrigemId : null,
                      isExpanded: true,
                      decoration: const InputDecoration(labelText: 'País de Origem *'),
                      items: _paises
                          .map(
                            (p) => DropdownMenuItem<String?>(
                              value: p.id,
                              child: Text('${p.nome} (${p.codigoIso})'),
                            ),
                          )
                          .toList(),
                      onChanged: (v) => setDialogState(() => paisOrigemId = v),
                      validator: (v) => v == null ? 'Selecione o país de origem' : null,
                    ),
                    const SizedBox(height: 10),
                    TextFormField(
                      controller: cidadeCtrl,
                      decoration: const InputDecoration(
                        labelText: 'Cidade / Região de Origem',
                        hintText: 'Ex.: Tucupita (Delta Amacuro), Santa Cruz de la Sierra',
                      ),
                    ),
                    const SizedBox(height: 10),
                    Row(
                      children: [
                        Expanded(
                          child: TextFormField(
                            controller: dataEntradaCtrl,
                            decoration: InputDecoration(
                              labelText: 'Data de Entrada (DD/MM/AAAA)',
                              hintText: 'Ex.: 15/03/2025',
                              suffixIcon: IconButton(
                                icon: const Icon(Icons.calendar_today_outlined),
                                onPressed: () => _selecionarDataBr(ctx, dataEntradaCtrl),
                              ),
                            ),
                            validator: (v) => DateBr.validar(v),
                          ),
                        ),
                        const SizedBox(width: 10),
                        Expanded(
                          child: TextFormField(
                            controller: pontoEntradaCtrl,
                            decoration: const InputDecoration(
                              labelText: 'Ponto de Entrada',
                              hintText: 'Ex.: Pacaraima - RR, Corumbá - MS',
                            ),
                          ),
                        ),
                      ],
                    ),
                    const SizedBox(height: 10),
                    DropdownButtonFormField<String?>(
                      initialValue: situacao,
                      isExpanded: true,
                      decoration: const InputDecoration(labelText: 'Situação Migratória'),
                      items: [
                        const DropdownMenuItem<String?>(
                          value: null,
                          child: Text('Não informada'),
                        ),
                        ..._situacoes.map(
                          (e) => DropdownMenuItem<String?>(value: e.key, child: Text(e.value)),
                        ),
                      ],
                      onChanged: (v) => setDialogState(() => situacao = v),
                    ),
                    const SizedBox(height: 10),
                    DropdownButtonFormField<String?>(
                      initialValue: docTipo,
                      isExpanded: true,
                      decoration: const InputDecoration(labelText: 'Documento Migratório'),
                      items: [
                        const DropdownMenuItem<String?>(
                          value: null,
                          child: Text('Não informado'),
                        ),
                        ..._documentos.map(
                          (e) => DropdownMenuItem<String?>(value: e.key, child: Text(e.value)),
                        ),
                      ],
                      onChanged: (v) => setDialogState(() => docTipo = v),
                    ),
                    const SizedBox(height: 10),
                    Row(
                      children: [
                        Expanded(
                          child: TextFormField(
                            controller: docNumeroCtrl,
                            enabled: docTipo != 'SEM_DOCUMENTO',
                            decoration: const InputDecoration(labelText: 'Número do Documento'),
                          ),
                        ),
                        const SizedBox(width: 10),
                        Expanded(
                          child: TextFormField(
                            controller: docValidadeCtrl,
                            decoration: InputDecoration(
                              labelText: 'Validade (DD/MM/AAAA)',
                              suffixIcon: IconButton(
                                icon: const Icon(Icons.calendar_today_outlined),
                                onPressed: () => _selecionarDataBr(ctx, docValidadeCtrl),
                              ),
                            ),
                            validator: (v) => DateBr.validar(v),
                          ),
                        ),
                      ],
                    ),
                    const SizedBox(height: 10),
                    DropdownButtonFormField<String?>(
                      initialValue:
                          _instituicoes.any((i) => i.id == abrigoId) ? abrigoId : null,
                      isExpanded: true,
                      decoration: const InputDecoration(
                        labelText: 'Abrigo / Instituição de Acolhimento',
                      ),
                      items: [
                        const DropdownMenuItem<String?>(
                          value: null,
                          child: Text('Não vinculado'),
                        ),
                        ..._instituicoes.map(
                          (i) => DropdownMenuItem<String?>(
                            value: i.id,
                            child: Text('${i.nome} (${i.tipo})', overflow: TextOverflow.ellipsis),
                          ),
                        ),
                      ],
                      onChanged: (v) => setDialogState(() => abrigoId = v),
                    ),
                    const SizedBox(height: 10),
                    TextFormField(
                      controller: dataAcolhimentoCtrl,
                      decoration: InputDecoration(
                        labelText: 'Data de Acolhimento (DD/MM/AAAA)',
                        suffixIcon: IconButton(
                          icon: const Icon(Icons.calendar_today_outlined),
                          onPressed: () => _selecionarDataBr(ctx, dataAcolhimentoCtrl),
                        ),
                      ),
                      validator: (v) => DateBr.validar(v),
                    ),
                    SwitchListTile(
                      contentPadding: EdgeInsets.zero,
                      title: const Text('Acompanhamento ACNUR / OIM / Operação Acolhida'),
                      value: acnurOim,
                      onChanged: (v) => setDialogState(() => acnurOim = v),
                    ),
                    const SizedBox(height: 6),
                    TextFormField(
                      controller: obsCtrl,
                      maxLines: 3,
                      decoration: const InputDecoration(labelText: 'Observações'),
                    ),
                  ],
                ),
              ),
            ),
          ),
          actions: [
            TextButton(
              onPressed: () => Navigator.of(ctx).pop(false),
              child: const Text('Cancelar'),
            ),
            FilledButton(
              onPressed: () async {
                if (!(formKey.currentState?.validate() ?? false)) return;
                final payload = <String, dynamic>{
                  if (existente == null) 'pessoa_id': pessoaId,
                  'pais_origem_id': paisOrigemId,
                  'cidade_origem': cidadeCtrl.text.trim().isEmpty ? null : cidadeCtrl.text.trim(),
                  'data_entrada': DateBr.brParaIso(dataEntradaCtrl.text),
                  'ponto_entrada':
                      pontoEntradaCtrl.text.trim().isEmpty ? null : pontoEntradaCtrl.text.trim(),
                  'situacao_migratoria': situacao,
                  'documento_tipo': docTipo,
                  'documento_numero':
                      (docTipo == 'SEM_DOCUMENTO' || docNumeroCtrl.text.trim().isEmpty)
                          ? null
                          : docNumeroCtrl.text.trim(),
                  'documento_validade': DateBr.brParaIso(docValidadeCtrl.text),
                  'instituicao_acolhimento_id': abrigoId,
                  'data_acolhimento': DateBr.brParaIso(dataAcolhimentoCtrl.text),
                  'acompanhamento_acnur_oim': acnurOim,
                  'observacoes': obsCtrl.text.trim().isEmpty ? null : obsCtrl.text.trim(),
                };

                try {
                  if (existente == null) {
                    await repo.criarMigracao(payload);
                  } else {
                    await repo.atualizarMigracao(existente.id, payload);
                  }
                  if (ctx.mounted) Navigator.of(ctx).pop(true);
                } catch (e) {
                  if (!ctx.mounted) return;
                  ScaffoldMessenger.of(ctx).showSnackBar(
                    SnackBar(content: Text('Erro ao salvar registro migratório: $e')),
                  );
                }
              },
              child: const Text('Salvar'),
            ),
          ],
        ),
      ),
    );

    if (salvou == true) {
      await _carregarTudo();
    }
  }

  Future<void> _excluir(PessoaMigracaoModel item) async {
    final nome = item.pessoa?.nomeExibicao ?? item.pessoaId;
    final confirmar = await showDialog<bool>(
      context: context,
      builder: (ctx) => AlertDialog(
        title: const Text('Excluir Registro Migratório'),
        content: Text('Deseja excluir o registro de migração de "$nome"?'),
        actions: [
          TextButton(
            onPressed: () => Navigator.of(ctx).pop(false),
            child: const Text('Cancelar'),
          ),
          FilledButton(
            onPressed: () => Navigator.of(ctx).pop(true),
            child: const Text('Excluir'),
          ),
        ],
      ),
    );
    if (confirmar != true) return;
    try {
      await ref.read(cadastroRepositoryProvider).excluirMigracao(item.id);
      await _carregarTudo();
    } catch (e) {
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Erro ao excluir registro: $e')),
      );
    }
  }

  @override
  Widget build(BuildContext context) {
    final podeEscrever = ref.watch(authProvider).hasPermission('cadastro:write');

    return Scaffold(
      appBar: AppBar(
        title: const Text('Migração Indígena'),
        actions: [
          IconButton(
            tooltip: 'Atualizar',
            icon: const Icon(Icons.refresh),
            onPressed: _carregarTudo,
          ),
        ],
      ),
      floatingActionButton: podeEscrever
          ? FloatingActionButton.extended(
              onPressed: () => _abrirFormulario(),
              icon: const Icon(Icons.add),
              label: const Text('Novo Registro'),
            )
          : null,
      body: Column(
        children: [
          Padding(
            padding: const EdgeInsets.fromLTRB(16, 16, 16, 8),
            child: Row(
              children: [
                Expanded(
                  flex: 2,
                  child: TextField(
                    decoration: const InputDecoration(
                      labelText: 'Buscar por nome, documento ou ponto de entrada',
                      prefixIcon: Icon(Icons.search),
                    ),
                    onChanged: (v) {
                      _busca = v;
                      _carregarTudo();
                    },
                  ),
                ),
                const SizedBox(width: 12),
                Expanded(
                  child: DropdownButtonFormField<String?>(
                    initialValue: _situacaoFiltro,
                    decoration: const InputDecoration(labelText: 'Situação'),
                    items: [
                      const DropdownMenuItem<String?>(
                        value: null,
                        child: Text('Todas'),
                      ),
                      ..._situacoes.map(
                        (e) => DropdownMenuItem<String?>(
                          value: e.key,
                          child: Text(e.value, overflow: TextOverflow.ellipsis),
                        ),
                      ),
                    ],
                    onChanged: (v) {
                      _situacaoFiltro = v;
                      _carregarTudo();
                    },
                  ),
                ),
              ],
            ),
          ),
          Expanded(
            child: _carregando
                ? const Center(child: CircularProgressIndicator())
                : _erro != null
                    ? Center(
                        child: Padding(
                          padding: const EdgeInsets.all(16),
                          child: Text('Erro ao carregar registros migratórios: $_erro'),
                        ),
                      )
                    : _itens.isEmpty
                        ? const Center(
                            child: Text('Nenhum registro de migração indígena cadastrado.'),
                          )
                        : ListView.separated(
                            itemCount: _itens.length,
                            separatorBuilder: (_, _) => const Divider(height: 1),
                            itemBuilder: (context, index) {
                              final item = _itens[index];
                              final titulo = item.pessoa?.nomeExibicao ?? item.pessoaId;
                              final sub = [
                                if (item.paisOrigem != null) 'Origem: ${item.paisOrigem!.nome}',
                                _labelSituacao(item.situacaoMigratoria),
                                if (item.dataEntrada != null)
                                  'Entrada: ${DateBr.isoParaBr(item.dataEntrada)}',
                                if (item.documentoTipo != null)
                                  '${item.documentoTipo}${item.documentoNumero != null ? ": ${item.documentoNumero}" : ""}',
                                if (item.instituicaoAcolhimento != null)
                                  'Acolhimento: ${item.instituicaoAcolhimento!.nome}',
                                if (item.acompanhamentoAcnurOim) 'ACNUR/OIM',
                              ].join(' • ');
                              return ListTile(
                                leading: const Icon(Icons.travel_explore_outlined),
                                title: Text(titulo),
                                subtitle: Text(sub),
                                trailing: podeEscrever
                                    ? Row(
                                        mainAxisSize: MainAxisSize.min,
                                        children: [
                                          IconButton(
                                            tooltip: 'Editar',
                                            icon: const Icon(Icons.edit_outlined),
                                            onPressed: () => _abrirFormulario(existente: item),
                                          ),
                                          IconButton(
                                            tooltip: 'Excluir',
                                            icon: const Icon(Icons.delete_outline),
                                            onPressed: () => _excluir(item),
                                          ),
                                        ],
                                      )
                                    : null,
                              );
                            },
                          ),
          ),
        ],
      ),
    );
  }
}
