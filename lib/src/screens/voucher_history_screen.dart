import 'package:flutter/material.dart';

import '../models/voucher.dart';
import '../services/student_service.dart';
import '../widgets/voucher_reward.dart';

class VoucherHistoryScreen extends StatefulWidget {
  const VoucherHistoryScreen({super.key, required this.service});

  final StudentService service;

  @override
  State<VoucherHistoryScreen> createState() => _VoucherHistoryScreenState();
}

class _VoucherHistoryScreenState extends State<VoucherHistoryScreen> {
  late Future<VoucherHistory> _history;

  @override
  void initState() {
    super.initState();
    _history = widget.service.fetchVoucherHistory();
  }

  void _reload() {
    setState(() => _history = widget.service.fetchVoucherHistory());
  }

  String _formatDate(BuildContext context, int timestamp) {
    final date = DateTime.fromMillisecondsSinceEpoch(timestamp * 1000);
    return MaterialLocalizations.of(context).formatCompactDate(date);
  }

  Widget _tile(Voucher voucher, {required bool used}) {
    final date = used ? voucher.usedAt : voucher.createdAt;
    final status = used
        ? 'Đã dùng'
        : switch (voucher.status) {
            'used' => 'Đã dùng',
            'expired' => 'Đã hết hạn',
            'inactive' => 'Đã ngừng áp dụng',
            _ => 'Có thể sử dụng',
          };
    return Card(
      child: Padding(
        padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            VoucherCode(
              key: ValueKey(voucher.code),
              code: voucher.code,
              canCopy: !used && voucher.status == 'available',
            ),
            Text(voucher.benefit),
            Text(status),
            if (date != null)
              Text(
                  '${used ? 'Ngày dùng' : 'Ngày nhận'} ${_formatDate(context, date)}'),
            if (voucher.expiresAt case final int expires
                when !used && expires > 0)
              Text('Hạn dùng ${_formatDate(context, expires)}'),
          ],
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) => Scaffold(
        appBar: AppBar(
          title: const Text('Lịch sử voucher'),
          actions: [
            IconButton(
              tooltip: 'Làm mới',
              onPressed: _reload,
              icon: const Icon(Icons.refresh),
            ),
          ],
        ),
        body: FutureBuilder<VoucherHistory>(
          future: _history,
          builder: (context, snapshot) {
            if (snapshot.connectionState != ConnectionState.done) {
              return const Center(child: CircularProgressIndicator());
            }
            final history = snapshot.data;
            if (history == null) {
              return Center(
                child: Column(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    const Text('Chưa tải được lịch sử voucher.'),
                    TextButton(
                        onPressed: _reload, child: const Text('Thử lại')),
                  ],
                ),
              );
            }
            final heading = Theme.of(context).textTheme.titleLarge;
            return ListView(
              padding: const EdgeInsets.all(16),
              children: [
                Text('Voucher đã nhận', style: heading),
                if (history.received.isEmpty)
                  const Text('Bạn chưa nhận voucher nào.'),
                for (final voucher in history.received)
                  _tile(voucher, used: false),
                const SizedBox(height: 24),
                Text('Voucher đã dùng', style: heading),
                if (history.used.isEmpty)
                  const Text('Bạn chưa dùng voucher nào.'),
                for (final voucher in history.used) _tile(voucher, used: true),
              ],
            );
          },
        ),
      );
}
