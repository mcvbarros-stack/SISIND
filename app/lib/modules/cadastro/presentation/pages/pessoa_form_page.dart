// ignore: deprecated_member_use
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../../core/utils/date_br.dart';
import '../../data/models/aldeia_model.dart';
import '../../data/models/pais_model.dart';
import '../../data/models/terra_indigena_model.dart';
import '../../data/repositories/cadastro_repository.dart';
import '../../domain/entities/etnia.dart';

/// Formulário de Cadastro de Pessoa com:
/// - Data de nascimento no padrão brasileiro (`DD/MM/AAAA`)
/// - Bloco de Endereço (com País, Estado, Município e GPS) visível para TODOS
/// - Bloco condicional "Dados Indígenas" (com menus suspensos dos cadastros oficiais)
class PessoaFormPage extends ConsumerStatefulWidget {
  const PessoaFormPage({super.key});

  @override
  ConsumerState<PessoaFormPage> createState() => _PessoaFormPageState();
}

class _PessoaFormPageState extends ConsumerState<PessoaFormPage> {
  final _formKey = GlobalKey<FormState>();

  // Dados pessoais
  final _nomeCivilCtrl = TextEditingController();
  final _nomeIndigenaCtrl = TextEditingController();
  final _cpfCtrl = TextEditingController();
  final _dataNascimentoCtrl = TextEditingController();
  final _nomeMaeCtrl = TextEditingController();
  String? _racaCor;

  // Endereço (para todas as pessoas)
  final _logradouroCtrl = TextEditingController();
  final _numeroCtrl = TextEditingController();
  final _bairroCtrl = TextEditingController();
  final _cepCtrl = TextEditingController();
  final _endLatCtrl = TextEditingController();
  final _endLngCtrl = TextEditingController();
  String? _endPaisId;
  String? _endEstadoId;
  String? _endMunicipioId;
  List<RefResumoModel> _endEstados = const [];
  List<RefResumoModel> _endMunicipios = const [];

  // Bloco condicional: Dados Indígenas (menus suspensos dos cadastros)
  String? _indEtniaId;
  String? _indTerraIndigenaId;
  String? _indAldeiaId;
  String? _indPaisId;
  String? _indEstadoId;
  String? _indMunicipioId;
  List<RefResumoModel> _indEstados = const [];
  List<RefResumoModel> _indMunicipios = const [];
  final _indLatCtrl = TextEditingController();
  final _indLngCtrl = TextEditingController();

  // Listas de referência carregadas da API
  List<PaisModel> _paises = const [];
  List<Etnia> _etnias = const [];
  List<TerraIndigenaModel> _terrasIndigenas = const [];
  List<AldeiaModel> _aldeias = const [];
  bool _carregandoReferencias = true;
  bool _salvando = false;

  static const _racas = <MapEntry<String, String>>[
    MapEntry('BRANCA', 'Branca'),
    MapEntry('PRETA', 'Preta'),
    MapEntry('PARDA', 'Parda'),
    MapEntry('AMARELA', 'Amarela'),
    MapEntry('INDIGENA', 'Indígena'),
    MapEntry('NAO_DECLARADA', 'Não declarada'),
  ];

  @override
  void initState() {
    super.initState();
    _carregarReferencias();
  }

  @override
  void dispose() {
    _nomeCivilCtrl.dispose();
    _nomeIndigenaCtrl.dispose();
    _cpfCtrl.dispose();
    _dataNascimentoCtrl.dispose();
    _nomeMaeCtrl.dispose();
    _logradouroCtrl.dispose();
    _numeroCtrl.dispose();
    _bairroCtrl.dispose();
    _cepCtrl.dispose();
    _endLatCtrl.dispose();
    _endLngCtrl.dispose();
    _indLatCtrl.dispose();
    _indLngCtrl.dispose();
    super.dispose();
  }

  String? _idBrasil(List<PaisModel> paises) {
    for (final p in paises) {
      if (p.codigoIso.toUpperCase() == 'BRA' || p.nome.toLowerCase() == 'brasil') {
        return p.id;
      }
    }
    return paises.isNotEmpty ? paises.first.id : null;
  }

  Future<void> _carregarReferencias() async {
    setState(() => _carregandoReferencias = true);
    try {
      final repo = ref.read(cadastroRepositoryProvider);
      final results = await Future.wait([
        repo.listarPaises(),
        repo.listarEtnias(),
        repo.listarTerrasIndigenas(),
        repo.listarAldeias(),
      ]);
      final paises = results[0] as List<PaisModel>;
      final brasilId = _idBrasil(paises);
      final estadosBrasil = brasilId != null
          ? await repo.listarEstados(paisId: brasilId)
          : const <RefResumoModel>[];

      if (!mounted) return;
      setState(() {
        _paises = paises;
        _etnias = results[1] as List<Etnia>;
        _terrasIndigenas = results[2] as List<TerraIndigenaModel>;
        _aldeias = results[3] as List<AldeiaModel>;
        _endPaisId = brasilId;
        _endEstados = estadosBrasil;
        _indPaisId = brasilId;
        _indEstados = estadosBrasil;
        _carregandoReferencias = false;
      });
    } catch (e) {
      if (!mounted) return;
      setState(() => _carregandoReferencias = false);
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Erro ao carregar cadastros auxiliares: $e')),
      );
    }
  }

  Future<void> _onEndPaisChanged(String? paisId) async {
    setState(() {
      _endPaisId = paisId;
      _endEstadoId = null;
      _endMunicipioId = null;
      _endEstados = const [];
      _endMunicipios = const [];
    });
    if (paisId == null) return;
    final estados = await ref.read(cadastroRepositoryProvider).listarEstados(paisId: paisId);
    if (!mounted) return;
    setState(() => _endEstados = estados);
  }

  Future<void> _onEndEstadoChanged(String? estadoId) async {
    setState(() {
      _endEstadoId = estadoId;
      _endMunicipioId = null;
      _endMunicipios = const [];
    });
    if (estadoId == null) return;
    final municipios =
        await ref.read(cadastroRepositoryProvider).listarMunicipios(estadoId: estadoId);
    if (!mounted) return;
    setState(() => _endMunicipios = municipios);
  }

  Future<void> _onIndPaisChanged(String? paisId) async {
    setState(() {
      _indPaisId = paisId;
      _indEstadoId = null;
      _indMunicipioId = null;
      _indEstados = const [];
      _indMunicipios = const [];
    });
    if (paisId == null) return;
    final estados = await ref.read(cadastroRepositoryProvider).listarEstados(paisId: paisId);
    if (!mounted) return;
    setState(() => _indEstados = estados);
  }

  Future<void> _onIndEstadoChanged(String? estadoId) async {
    setState(() {
      _indEstadoId = estadoId;
      _indMunicipioId = null;
      _indMunicipios = const [];
    });
    if (estadoId == null) return;
    final municipios =
        await ref.read(cadastroRepositoryProvider).listarMunicipios(estadoId: estadoId);
    if (!mounted) return;
    setState(() => _indMunicipios = municipios);
  }

  double? _parseCoord(String text) {
    final normalized = text.trim().replaceAll(',', '.');
    if (normalized.isEmpty) return null;
    return double.tryParse(normalized);
  }

  Future<void> _selecionarDataNascimento() async {
    final inicial = DateBr.parse(_dataNascimentoCtrl.text) ?? DateTime(1995, 1, 1);
    final escolhida = await showDatePicker(
      context: context,
      initialDate: inicial,
      firstDate: DateTime(1900),
      lastDate: DateTime.now(),
    );
    if (escolhida != null) {
      _dataNascimentoCtrl.text = DateBr.formatar(escolhida);
    }
  }

  Future<void> _salvar() async {
    if (!_formKey.currentState!.validate()) return;

    setState(() => _salvando = true);
    try {
      final repo = ref.read(cadastroRepositoryProvider);
      final cpfLimpo = _cpfCtrl.text.replaceAll(RegExp(r'\D'), '');
      final dataNascIso = DateBr.brParaIso(_dataNascimentoCtrl.text);
      final nomeMae = _nomeMaeCtrl.text.trim();

      bool ignorarDuplicidade = false;
      final candidatos = await repo.verificarDuplicidadePessoa({
        'nome_civil': _nomeCivilCtrl.text.trim(),
        if (_nomeIndigenaCtrl.text.trim().isNotEmpty)
          'nome_indigena': _nomeIndigenaCtrl.text.trim(),
        if (dataNascIso != null) 'data_nascimento': dataNascIso,
        if (nomeMae.isNotEmpty) 'nome_mae': nomeMae,
        if (cpfLimpo.isNotEmpty) 'cpf': cpfLimpo,
      });

      if (candidatos.isNotEmpty && mounted) {
        final confirmar = await showDialog<bool>(
          context: context,
          builder: (ctx) => AlertDialog(
            title: const Text('Alerta de Possível Duplicidade'),
            content: SizedBox(
              width: 500,
              child: Column(
                mainAxisSize: MainAxisSize.min,
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  const Text(
                    'Foram encontrados cadastros semelhantes no SISIND. '
                    'Verifique antes de prosseguir:',
                  ),
                  const SizedBox(height: 10),
                  ...candidatos.take(5).map(
                        (c) => ListTile(
                          dense: true,
                          contentPadding: EdgeInsets.zero,
                          title: Text('${c.nomeCivil} (similaridade ${c.score}%)'),
                          subtitle: Text(
                            [
                              ...c.motivos,
                              if (c.dataNascimento != null)
                                'Nasc.: ${DateBr.isoParaBr(c.dataNascimento)}',
                              if (c.nomeMae != null) 'Mãe: ${c.nomeMae}',
                            ].join(' • '),
                          ),
                        ),
                      ),
                ],
              ),
            ),
            actions: [
              TextButton(
                onPressed: () => Navigator.of(ctx).pop(false),
                child: const Text('Cancelar'),
              ),
              FilledButton(
                onPressed: () => Navigator.of(ctx).pop(true),
                child: const Text('Confirmar Novo Cadastro'),
              ),
            ],
          ),
        );
        if (confirmar != true) {
          if (mounted) setState(() => _salvando = false);
          return;
        }
        ignorarDuplicidade = true;
      }

      String? nomeEtniaSel;
      if (_indEtniaId != null) {
        for (final e in _etnias) {
          if (e.id == _indEtniaId) {
            nomeEtniaSel = e.nome;
            break;
          }
        }
      }
      String? nomeTiSel;
      if (_indTerraIndigenaId != null) {
        for (final ti in _terrasIndigenas) {
          if (ti.id == _indTerraIndigenaId) {
            nomeTiSel = ti.nome;
            break;
          }
        }
      }
      String? nomeAldeiaSel;
      if (_indAldeiaId != null) {
        for (final a in _aldeias) {
          if (a.id == _indAldeiaId) {
            nomeAldeiaSel = a.nome;
            break;
          }
        }
      }

      final payload = <String, dynamic>{
        'nome_civil': _nomeCivilCtrl.text.trim(),
        if (_nomeIndigenaCtrl.text.trim().isNotEmpty)
          'nome_indigena': _nomeIndigenaCtrl.text.trim(),
        if (cpfLimpo.isNotEmpty) 'cpf': cpfLimpo,
        if (dataNascIso != null) 'data_nascimento': dataNascIso,
        if (nomeMae.isNotEmpty) 'nome_mae': nomeMae,
        if (_racaCor != null) 'raca_cor': _racaCor,
        'enderecos': [
          {
            'logradouro': _logradouroCtrl.text.trim(),
            'numero': _numeroCtrl.text.trim(),
            'bairro': _bairroCtrl.text.trim(),
            'cep': _cepCtrl.text.replaceAll(RegExp(r'\D'), ''),
            'pais_id': _endPaisId,
            'estado_id': _endEstadoId,
            'municipio_id': _endMunicipioId,
            'principal': true,
            'latitude': _parseCoord(_endLatCtrl.text),
            'longitude': _parseCoord(_endLngCtrl.text),
            'coordenada_restrita': true,
          },
        ],
        if (_racaCor == 'INDIGENA')
          'dados_indigenas': {
            'etnia_id': _indEtniaId,
            'etnia_nome_informado': nomeEtniaSel,
            'terra_indigena_id': _indTerraIndigenaId,
            'terra_indigena_nome_informado': nomeTiSel,
            'aldeia_id': _indAldeiaId,
            'aldeia_nome_informado': nomeAldeiaSel,
            'pais_id': _indPaisId,
            'estado_id': _indEstadoId,
            'municipio_id': _indMunicipioId,
            'latitude': _parseCoord(_indLatCtrl.text),
            'longitude': _parseCoord(_indLngCtrl.text),
            'coordenada_restrita': true,
          },
      };

      await repo.criarPessoa(payload, ignorarDuplicidade: ignorarDuplicidade);

      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Cadastro salvo com sucesso.')),
      );
      Navigator.of(context).maybePop();
    } catch (e) {
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Erro ao salvar cadastro: $e')),
      );
    } finally {
      if (mounted) setState(() => _salvando = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final isIndigena = _racaCor == 'INDIGENA';

    return Scaffold(
      appBar: AppBar(
        title: const Text('Cadastro de Pessoa'),
        actions: [
          IconButton(
            tooltip: 'Recarregar listas',
            icon: const Icon(Icons.refresh),
            onPressed: _carregarReferencias,
          ),
        ],
      ),
      body: _carregandoReferencias
          ? const Center(child: CircularProgressIndicator())
          : Form(
              key: _formKey,
              child: ListView(
                padding: const EdgeInsets.all(16),
                children: [
                  Text('Dados Pessoais', style: Theme.of(context).textTheme.titleMedium),
                  const SizedBox(height: 12),
                  TextFormField(
                    controller: _nomeCivilCtrl,
                    decoration: const InputDecoration(labelText: 'Nome civil *'),
                    validator: (v) =>
                        (v == null || v.trim().length < 2) ? 'Informe o nome civil' : null,
                  ),
                  const SizedBox(height: 12),
                  TextFormField(
                    controller: _nomeIndigenaCtrl,
                    decoration: const InputDecoration(labelText: 'Nome indígena (opcional)'),
                  ),
                  const SizedBox(height: 12),
                  Row(
                    children: [
                      Expanded(
                        child: TextFormField(
                          controller: _cpfCtrl,
                          decoration: const InputDecoration(labelText: 'CPF (somente números)'),
                        ),
                      ),
                      const SizedBox(width: 12),
                      Expanded(
                        child: DropdownButtonFormField<String>(
                          initialValue: _racaCor,
                          decoration: const InputDecoration(labelText: 'Raça / Cor (IBGE)'),
                          items: _racas
                              .map(
                                (item) => DropdownMenuItem<String>(
                                  value: item.key,
                                  child: Text(item.value),
                                ),
                              )
                              .toList(),
                          onChanged: (value) => setState(() => _racaCor = value),
                        ),
                      ),
                    ],
                  ),
                  const SizedBox(height: 12),
                  Row(
                    children: [
                      Expanded(
                        child: TextFormField(
                          controller: _dataNascimentoCtrl,
                          keyboardType: TextInputType.datetime,
                          decoration: InputDecoration(
                            labelText: 'Data de nascimento (DD/MM/AAAA)',
                            hintText: 'Ex.: 15/03/1995',
                            suffixIcon: IconButton(
                              icon: const Icon(Icons.calendar_today_outlined),
                              onPressed: _selecionarDataNascimento,
                            ),
                          ),
                          validator: (v) => DateBr.validar(v),
                        ),
                      ),
                      const SizedBox(width: 12),
                      Expanded(
                        child: TextFormField(
                          controller: _nomeMaeCtrl,
                          decoration: const InputDecoration(labelText: 'Nome da mãe'),
                        ),
                      ),
                    ],
                  ),

                  // Bloco condicional: só abre quando Raça / Cor == Indígena
                  if (isIndigena) ...[
                    const SizedBox(height: 20),
                    Card(
                      color:
                          Theme.of(context).colorScheme.primaryContainer.withValues(alpha: 0.35),
                      child: Padding(
                        padding: const EdgeInsets.all(16),
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Row(
                              children: [
                                const Icon(Icons.public_outlined),
                                const SizedBox(width: 8),
                                Expanded(
                                  child: Text(
                                    'Dados Indígenas (obrigatório para raça Indígena)',
                                    style: Theme.of(context).textTheme.titleMedium,
                                  ),
                                ),
                              ],
                            ),
                            const SizedBox(height: 12),
                            DropdownButtonFormField<String?>(
                              key: ValueKey('ind_etnia_${_etnias.length}'),
                              initialValue: _etnias.any((e) => e.id == _indEtniaId)
                                  ? _indEtniaId
                                  : null,
                              isExpanded: true,
                              decoration: const InputDecoration(labelText: 'Nome da Etnia *'),
                              items: _etnias
                                  .map(
                                    (e) => DropdownMenuItem<String?>(
                                      value: e.id,
                                      child: Text(e.nome, overflow: TextOverflow.ellipsis),
                                    ),
                                  )
                                  .toList(),
                              validator: (v) =>
                                  isIndigena && v == null ? 'Selecione a etnia' : null,
                              onChanged: (v) => setState(() => _indEtniaId = v),
                            ),
                            const SizedBox(height: 12),
                            DropdownButtonFormField<String?>(
                              key: ValueKey('ind_ti_${_terrasIndigenas.length}'),
                              initialValue:
                                  _terrasIndigenas.any((t) => t.id == _indTerraIndigenaId)
                                      ? _indTerraIndigenaId
                                      : null,
                              isExpanded: true,
                              decoration: InputDecoration(
                                labelText: 'Nome da Terra Indígena',
                                helperText: _terrasIndigenas.isEmpty
                                    ? 'Nenhuma Terra Indígena cadastrada ainda'
                                    : null,
                              ),
                              items: [
                                const DropdownMenuItem<String?>(
                                  value: null,
                                  child: Text('Não vinculada / Fora de TI'),
                                ),
                                ..._terrasIndigenas.map(
                                  (ti) => DropdownMenuItem<String?>(
                                    value: ti.id,
                                    child: Text(ti.nome, overflow: TextOverflow.ellipsis),
                                  ),
                                ),
                              ],
                              onChanged: (v) => setState(() => _indTerraIndigenaId = v),
                            ),
                            const SizedBox(height: 12),
                            DropdownButtonFormField<String?>(
                              key: ValueKey('ind_aldeia_${_aldeias.length}'),
                              initialValue:
                                  _aldeias.any((a) => a.id == _indAldeiaId) ? _indAldeiaId : null,
                              isExpanded: true,
                              decoration: InputDecoration(
                                labelText: 'Nome da Aldeia',
                                helperText: _aldeias.isEmpty
                                    ? 'Nenhuma Aldeia cadastrada ainda'
                                    : null,
                              ),
                              items: [
                                const DropdownMenuItem<String?>(
                                  value: null,
                                  child: Text('Não vinculada'),
                                ),
                                ..._aldeias.map(
                                  (a) => DropdownMenuItem<String?>(
                                    value: a.id,
                                    child: Text(a.nome, overflow: TextOverflow.ellipsis),
                                  ),
                                ),
                              ],
                              onChanged: (v) => setState(() => _indAldeiaId = v),
                            ),
                            const SizedBox(height: 12),
                            Row(
                              children: [
                                Expanded(
                                  child: DropdownButtonFormField<String?>(
                                    key: ValueKey('ind_pais_$_indPaisId'),
                                    initialValue: _paises.any((p) => p.id == _indPaisId)
                                        ? _indPaisId
                                        : null,
                                    isExpanded: true,
                                    decoration: const InputDecoration(labelText: 'País'),
                                    items: [
                                      const DropdownMenuItem<String?>(
                                        value: null,
                                        child: Text('Não informado'),
                                      ),
                                      ..._paises.map(
                                        (p) => DropdownMenuItem<String?>(
                                          value: p.id,
                                          child: Text(p.nome, overflow: TextOverflow.ellipsis),
                                        ),
                                      ),
                                    ],
                                    onChanged: _onIndPaisChanged,
                                  ),
                                ),
                                const SizedBox(width: 12),
                                Expanded(
                                  child: DropdownButtonFormField<String?>(
                                    key: ValueKey('ind_uf_${_indPaisId}_$_indEstadoId'),
                                    initialValue: _indEstados.any((e) => e.id == _indEstadoId)
                                        ? _indEstadoId
                                        : null,
                                    isExpanded: true,
                                    decoration: const InputDecoration(labelText: 'Estado (UF)'),
                                    items: [
                                      const DropdownMenuItem<String?>(
                                        value: null,
                                        child: Text('Selecione o estado'),
                                      ),
                                      ..._indEstados.map(
                                        (e) => DropdownMenuItem<String?>(
                                          value: e.id,
                                          child: Text(e.nome, overflow: TextOverflow.ellipsis),
                                        ),
                                      ),
                                    ],
                                    onChanged: _onIndEstadoChanged,
                                  ),
                                ),
                                const SizedBox(width: 12),
                                Expanded(
                                  child: DropdownButtonFormField<String?>(
                                    key: ValueKey(
                                      'ind_mun_${_indEstadoId}_${_indMunicipios.length}_$_indMunicipioId',
                                    ),
                                    initialValue:
                                        _indMunicipios.any((m) => m.id == _indMunicipioId)
                                            ? _indMunicipioId
                                            : null,
                                    isExpanded: true,
                                    decoration: const InputDecoration(labelText: 'Município'),
                                    items: [
                                      const DropdownMenuItem<String?>(
                                        value: null,
                                        child: Text('Selecione o município'),
                                      ),
                                      ..._indMunicipios.map(
                                        (m) => DropdownMenuItem<String?>(
                                          value: m.id,
                                          child: Text(m.nome, overflow: TextOverflow.ellipsis),
                                        ),
                                      ),
                                    ],
                                    onChanged: (v) => setState(() => _indMunicipioId = v),
                                  ),
                                ),
                              ],
                            ),
                            const SizedBox(height: 12),
                            Row(
                              children: [
                                Expanded(
                                  child: TextFormField(
                                    controller: _indLatCtrl,
                                    decoration: const InputDecoration(
                                      labelText: 'Latitude (Aldeia/TI)',
                                      hintText: 'Ex.: 2.823500',
                                    ),
                                  ),
                                ),
                                const SizedBox(width: 12),
                                Expanded(
                                  child: TextFormField(
                                    controller: _indLngCtrl,
                                    decoration: const InputDecoration(
                                      labelText: 'Longitude (Aldeia/TI)',
                                      hintText: 'Ex.: -60.675800',
                                    ),
                                  ),
                                ),
                              ],
                            ),
                          ],
                        ),
                      ),
                    ),
                  ],

                  const SizedBox(height: 20),
                  Text(
                    'Endereço e Localização (para todos os cadastros)',
                    style: Theme.of(context).textTheme.titleMedium,
                  ),
                  const SizedBox(height: 12),
                  Row(
                    children: [
                      Expanded(
                        flex: 3,
                        child: TextFormField(
                          controller: _logradouroCtrl,
                          decoration: const InputDecoration(labelText: 'Logradouro'),
                        ),
                      ),
                      const SizedBox(width: 12),
                      Expanded(
                        child: TextFormField(
                          controller: _numeroCtrl,
                          decoration: const InputDecoration(labelText: 'Número'),
                        ),
                      ),
                    ],
                  ),
                  const SizedBox(height: 12),
                  Row(
                    children: [
                      Expanded(
                        child: TextFormField(
                          controller: _bairroCtrl,
                          decoration: const InputDecoration(labelText: 'Bairro / Comunidade'),
                        ),
                      ),
                      const SizedBox(width: 12),
                      Expanded(
                        child: TextFormField(
                          controller: _cepCtrl,
                          decoration: const InputDecoration(labelText: 'CEP'),
                        ),
                      ),
                    ],
                  ),
                  const SizedBox(height: 12),
                  Row(
                    children: [
                      Expanded(
                        child: DropdownButtonFormField<String?>(
                          key: ValueKey('end_pais_$_endPaisId'),
                          initialValue:
                              _paises.any((p) => p.id == _endPaisId) ? _endPaisId : null,
                          isExpanded: true,
                          decoration: const InputDecoration(labelText: 'País'),
                          items: [
                            const DropdownMenuItem<String?>(
                              value: null,
                              child: Text('Não informado'),
                            ),
                            ..._paises.map(
                              (p) => DropdownMenuItem<String?>(
                                value: p.id,
                                child: Text(p.nome, overflow: TextOverflow.ellipsis),
                              ),
                            ),
                          ],
                          onChanged: _onEndPaisChanged,
                        ),
                      ),
                      const SizedBox(width: 12),
                      Expanded(
                        child: DropdownButtonFormField<String?>(
                          key: ValueKey('end_uf_${_endPaisId}_$_endEstadoId'),
                          initialValue:
                              _endEstados.any((e) => e.id == _endEstadoId) ? _endEstadoId : null,
                          isExpanded: true,
                          decoration: const InputDecoration(labelText: 'Estado (UF)'),
                          items: [
                            const DropdownMenuItem<String?>(
                              value: null,
                              child: Text('Selecione o estado'),
                            ),
                            ..._endEstados.map(
                              (e) => DropdownMenuItem<String?>(
                                value: e.id,
                                child: Text(e.nome, overflow: TextOverflow.ellipsis),
                              ),
                            ),
                          ],
                          onChanged: _onEndEstadoChanged,
                        ),
                      ),
                      const SizedBox(width: 12),
                      Expanded(
                        child: DropdownButtonFormField<String?>(
                          key: ValueKey(
                            'end_mun_${_endEstadoId}_${_endMunicipios.length}_$_endMunicipioId',
                          ),
                          initialValue: _endMunicipios.any((m) => m.id == _endMunicipioId)
                              ? _endMunicipioId
                              : null,
                          isExpanded: true,
                          decoration: const InputDecoration(labelText: 'Município'),
                          items: [
                            const DropdownMenuItem<String?>(
                              value: null,
                              child: Text('Selecione o município'),
                            ),
                            ..._endMunicipios.map(
                              (m) => DropdownMenuItem<String?>(
                                value: m.id,
                                child: Text(m.nome, overflow: TextOverflow.ellipsis),
                              ),
                            ),
                          ],
                          onChanged: (v) => setState(() => _endMunicipioId = v),
                        ),
                      ),
                    ],
                  ),
                  const SizedBox(height: 12),
                  Row(
                    children: [
                      Expanded(
                        child: TextFormField(
                          controller: _endLatCtrl,
                          decoration: const InputDecoration(
                            labelText: 'Latitude (Endereço)',
                            hintText: 'Ex.: 2.823500',
                          ),
                        ),
                      ),
                      const SizedBox(width: 12),
                      Expanded(
                        child: TextFormField(
                          controller: _endLngCtrl,
                          decoration: const InputDecoration(
                            labelText: 'Longitude (Endereço)',
                            hintText: 'Ex.: -60.675800',
                          ),
                        ),
                      ),
                    ],
                  ),
                  const SizedBox(height: 24),
                  FilledButton.icon(
                    onPressed: _salvando ? null : _salvar,
                    icon: const Icon(Icons.save_outlined),
                    label: Text(_salvando ? 'Salvando...' : 'Salvar Cadastro'),
                  ),
                ],
              ),
            ),
    );
  }
}
