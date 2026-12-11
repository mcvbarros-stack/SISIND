// ignore: deprecated_member_use
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../data/repositories/cadastro_repository.dart';

/// Formulário de Cadastro de Pessoa com:
/// - Bloco de Endereço contendo coordenadas geográficas (Latitude / Longitude)
/// - Abertura condicional do bloco "Dados Indígenas" ao marcar Raça = "Indígena"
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

  // Endereço com coordenadas geográficas
  final _logradouroCtrl = TextEditingController();
  final _numeroCtrl = TextEditingController();
  final _bairroCtrl = TextEditingController();
  final _cepCtrl = TextEditingController();
  final _endLatCtrl = TextEditingController();
  final _endLngCtrl = TextEditingController();

  // Bloco condicional: Dados Indígenas (abre quando _racaCor == 'INDIGENA')
  final _etniaNomeCtrl = TextEditingController();
  final _terraIndigenaCtrl = TextEditingController();
  final _aldeiaNomeCtrl = TextEditingController();
  final _indLatCtrl = TextEditingController();
  final _indLngCtrl = TextEditingController();
  final _indMunicipioCtrl = TextEditingController();
  final _indEstadoCtrl = TextEditingController();
  final _indPaisCtrl = TextEditingController(text: 'Brasil');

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
    _etniaNomeCtrl.dispose();
    _terraIndigenaCtrl.dispose();
    _aldeiaNomeCtrl.dispose();
    _indLatCtrl.dispose();
    _indLngCtrl.dispose();
    _indMunicipioCtrl.dispose();
    _indEstadoCtrl.dispose();
    _indPaisCtrl.dispose();
    super.dispose();
  }

  double? _parseCoord(String text) {
    final normalized = text.trim().replaceAll(',', '.');
    if (normalized.isEmpty) return null;
    return double.tryParse(normalized);
  }

  Future<void> _selecionarDataNascimento() async {
    final inicial = DateTime.tryParse(_dataNascimentoCtrl.text) ?? DateTime(1995, 1, 1);
    final escolhida = await showDatePicker(
      context: context,
      initialDate: inicial,
      firstDate: DateTime(1900),
      lastDate: DateTime.now(),
    );
    if (escolhida != null) {
      final mm = escolhida.month.toString().padLeft(2, '0');
      final dd = escolhida.day.toString().padLeft(2, '0');
      _dataNascimentoCtrl.text = '${escolhida.year}-$mm-$dd';
    }
  }

  Future<void> _salvar() async {
    if (!_formKey.currentState!.validate()) return;

    setState(() => _salvando = true);
    try {
      final repo = ref.read(cadastroRepositoryProvider);
      final cpfLimpo = _cpfCtrl.text.replaceAll(RegExp(r'\D'), '');
      final dataNasc = _dataNascimentoCtrl.text.trim();
      final nomeMae = _nomeMaeCtrl.text.trim();

      bool ignorarDuplicidade = false;
      final candidatos = await repo.verificarDuplicidadePessoa({
        'nome_civil': _nomeCivilCtrl.text.trim(),
        if (_nomeIndigenaCtrl.text.trim().isNotEmpty)
          'nome_indigena': _nomeIndigenaCtrl.text.trim(),
        if (dataNasc.isNotEmpty) 'data_nascimento': dataNasc,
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
                              if (c.dataNascimento != null) 'Nasc.: ${c.dataNascimento}',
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

      final payload = <String, dynamic>{
        'nome_civil': _nomeCivilCtrl.text.trim(),
        if (_nomeIndigenaCtrl.text.trim().isNotEmpty)
          'nome_indigena': _nomeIndigenaCtrl.text.trim(),
        if (cpfLimpo.isNotEmpty) 'cpf': cpfLimpo,
        if (dataNasc.isNotEmpty) 'data_nascimento': dataNasc,
        if (nomeMae.isNotEmpty) 'nome_mae': nomeMae,
        if (_racaCor != null) 'raca_cor': _racaCor,
        'enderecos': [
          {
            'logradouro': _logradouroCtrl.text.trim(),
            'numero': _numeroCtrl.text.trim(),
            'bairro': _bairroCtrl.text.trim(),
            'cep': _cepCtrl.text.replaceAll(RegExp(r'\D'), ''),
            'principal': true,
            'latitude': _parseCoord(_endLatCtrl.text),
            'longitude': _parseCoord(_endLngCtrl.text),
            'coordenada_restrita': true,
          },
        ],
        if (_racaCor == 'INDIGENA')
          'dados_indigenas': {
            'etnia_nome_informado': _etniaNomeCtrl.text.trim(),
            'terra_indigena_nome_informado': _terraIndigenaCtrl.text.trim(),
            'aldeia_nome_informado': _aldeiaNomeCtrl.text.trim(),
            'latitude': _parseCoord(_indLatCtrl.text),
            'longitude': _parseCoord(_indLngCtrl.text),
            'coordenada_restrita': true,
            'observacoes':
                'Município: ${_indMunicipioCtrl.text.trim()} | Estado: ${_indEstadoCtrl.text.trim()} | País: ${_indPaisCtrl.text.trim()}',
          },
      };

      await repo.criarPessoa(payload, ignorarDuplicidade: ignorarDuplicidade);

      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Cadastro salvo com sucesso.')),
      );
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
      ),
      body: Form(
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
                    decoration: InputDecoration(
                      labelText: 'Data de nascimento (AAAA-MM-DD)',
                      suffixIcon: IconButton(
                        icon: const Icon(Icons.calendar_today_outlined),
                        onPressed: _selecionarDataNascimento,
                      ),
                    ),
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
                color: Theme.of(context).colorScheme.primaryContainer.withValues(alpha: 0.35),
                child: Padding(
                  padding: const EdgeInsets.all(16),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Row(
                        children: [
                          const Icon(Icons.public_outlined),
                          const SizedBox(width: 8),
                          Text(
                            'Dados Indígenas (obrigatório para raça Indígena)',
                            style: Theme.of(context).textTheme.titleMedium,
                          ),
                        ],
                      ),
                      const SizedBox(height: 12),
                      TextFormField(
                        controller: _etniaNomeCtrl,
                        decoration: const InputDecoration(labelText: 'Nome da Etnia *'),
                        validator: (v) => isIndigena && (v == null || v.trim().isEmpty)
                            ? 'Informe a etnia'
                            : null,
                      ),
                      const SizedBox(height: 12),
                      TextFormField(
                        controller: _terraIndigenaCtrl,
                        decoration: const InputDecoration(
                          labelText: 'Nome da Terra Indígena',
                        ),
                      ),
                      const SizedBox(height: 12),
                      TextFormField(
                        controller: _aldeiaNomeCtrl,
                        decoration: const InputDecoration(labelText: 'Nome da Aldeia'),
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
                      const SizedBox(height: 12),
                      Row(
                        children: [
                          Expanded(
                            child: TextFormField(
                              controller: _indMunicipioCtrl,
                              decoration: const InputDecoration(labelText: 'Município'),
                            ),
                          ),
                          const SizedBox(width: 12),
                          Expanded(
                            child: TextFormField(
                              controller: _indEstadoCtrl,
                              decoration: const InputDecoration(labelText: 'Estado (UF)'),
                            ),
                          ),
                          const SizedBox(width: 12),
                          Expanded(
                            child: TextFormField(
                              controller: _indPaisCtrl,
                              decoration: const InputDecoration(labelText: 'País'),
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
              'Endereço e Coordenadas Geográficas',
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
