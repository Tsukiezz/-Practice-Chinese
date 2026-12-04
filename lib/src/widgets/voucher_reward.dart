import 'package:flutter/material.dart';
import 'package:flutter/services.dart';

import '../models/voucher.dart';

Future<void> showVoucherReward(BuildContext context, Voucher? voucher) async {
  if (voucher == null) return;
  await showDialog<void>(
    context: context,
    builder: (dialogContext) => AlertDialog(
      icon: const Icon(Icons.celebration_outlined),
      title: const Text('Chúc mừng bạn đạt 100 điểm!'),
      content: Column(
        mainAxisSize: MainAxisSize.min,
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text('Bạn nhận được voucher ${voucher.benefit.toLowerCase()}.'),
          const SizedBox(height: 12),
          VoucherCode(code: voucher.code),
          const SizedBox(height: 8),
          const Text('Bạn có thể xem lại mã trong Cá nhân → Lịch sử voucher.'),
        ],
      ),
      actions: [
        FilledButton(
          onPressed: () => Navigator.of(dialogContext).pop(),
          child: const Text('Xong'),
        ),
      ],
    ),
  );
}

class VoucherCode extends StatefulWidget {
  const VoucherCode({super.key, required this.code, this.canCopy = true});

  final String code;
  final bool canCopy;

  @override
  State<VoucherCode> createState() => _VoucherCodeState();
}

class _VoucherCodeState extends State<VoucherCode> {
  bool _copied = false;

  Future<void> _copy() async {
    try {
      await Clipboard.setData(ClipboardData(text: widget.code));
      if (mounted) setState(() => _copied = true);
    } catch (_) {
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Hãy chọn mã để sao chép thủ công.')),
      );
    }
  }

  @override
  Widget build(BuildContext context) => Row(
        children: [
          Flexible(
            child: SelectableText(
              widget.code,
              style: const TextStyle(fontWeight: FontWeight.bold),
            ),
          ),
          if (widget.canCopy)
            IconButton(
              onPressed: _copy,
              tooltip: _copied ? 'Đã sao chép mã' : 'Sao chép mã',
              icon: Icon(_copied ? Icons.check : Icons.content_copy_outlined),
            ),
        ],
      );
}
