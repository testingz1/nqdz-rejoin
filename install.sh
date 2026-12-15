#!/data/data/com.termux/files/usr/bin/bash
# Nqdz Rejoin - cài đặt 1 lệnh trong Termux:
#   . <(curl -fsSL https://raw.githubusercontent.com/testingz1/nqdz-rejoin/main/install.sh)

RJ_BASE="${RJ_BASE:-https://raw.githubusercontent.com/testingz1/nqdz-rejoin/main}"
RJ_DIR="$HOME/nqdz-rejoin"

export DEBIAN_FRONTEND=noninteractive
APT_OPTS='-y -o Dpkg::Options::=--force-confold -o Dpkg::Options::=--force-confdef'
if command -v python >/dev/null 2>&1 && command -v curl >/dev/null 2>&1; then
  echo -e "\033[1;32m[Nqdz Rejoin] Đã có python, bỏ qua bước cài.\033[0m"
else
  echo -e "\033[1;36m[Nqdz Rejoin] Đang cài python (lần đầu mất 1-3 phút)...\033[0m"
  apt-get update $APT_OPTS
  apt-get install $APT_OPTS python curl || { echo -e "\033[1;31mCài python lỗi. Thử: termux-change-repo rồi chạy lại lệnh cài.\033[0m"; return 1 2>/dev/null || exit 1; }
fi

mkdir -p "$RJ_DIR"
# chuyển cấu hình từ bản cũ (vichop-rejoin) nếu có
if [ -f "$HOME/vichop-rejoin/config.json" ] && [ ! -f "$RJ_DIR/config.json" ]; then
  cp "$HOME/vichop-rejoin/config.json" "$RJ_DIR/config.json"
fi
for f in rejoin.py HUONG-DAN.md; do
  echo -e "\033[1;36m[Nqdz Rejoin] Tải $f\033[0m"
  if ! curl -fsSL "$RJ_BASE/$f?t=$(date +%s)" -o "$RJ_DIR/$f.new"; then
    echo -e "\033[1;31mKhông tải được $f từ $RJ_BASE\033[0m"
    rm -f "$RJ_DIR/$f.new"
    return 1 2>/dev/null || exit 1
  fi
  mv -f "$RJ_DIR/$f.new" "$RJ_DIR/$f"
done

# key đi kèm lệnh cài (bot Nqdz Hub gửi sẵn) thì lưu lại, lần sau không phải nhập
if [ -n "$RJ_KEY" ]; then
  printf '%s' "$RJ_KEY" > "$RJ_DIR/key.txt"
  unset RJ_KEY
fi

# lệnh tắt: gõ "rejoin" để mở menu, "rejoin --auto" để vào thẳng auto rejoin
cat > "$PREFIX/bin/rejoin" <<EOF
#!/data/data/com.termux/files/usr/bin/bash
export RJ_OWNER_UID=\$(id -u)
exec su -c "export PATH=\\\$PATH:$PREFIX/bin && export TERM=xterm-256color && export HOME=$HOME && export PREFIX=$PREFIX && export TMPDIR=$PREFIX/tmp && export LD_LIBRARY_PATH=$PREFIX/lib && export RJ_OWNER_UID=\$RJ_OWNER_UID && cd $RJ_DIR && exec $PREFIX/bin/python rejoin.py \$*"
EOF
chmod +x "$PREFIX/bin/rejoin"

echo -e "\033[1;32m[Nqdz Rejoin] Cài xong! Gõ lệnh:  rejoin\033[0m"
