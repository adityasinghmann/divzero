import java.io.*;
import java.util.*;

public class Main {
    static String decode(String s) {
        //@ start
        Deque<String> texts = new ArrayDeque<>();
        Deque<Integer> counts = new ArrayDeque<>();
        StringBuilder text = new StringBuilder();
        int times = 0;
        for (char c : s.toCharArray()) {
            //@ digit
            if (Character.isDigit(c)) {
                times = times * 10 + (c - '0');
            //@ open
            } else if (c == '[') {
                texts.push(text.toString());
                counts.push(times);
                text = new StringBuilder();
                times = 0;
            //@ close
            } else if (c == ']') {
                String inside = text.toString().repeat(counts.pop());
                text = new StringBuilder(texts.pop()).append(inside);
            //@ letter
            } else {
                text.append(c);
            }
        //@ -
        }
        //@ done
        return text.toString();
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        System.out.println(decode(in.readLine().trim()));
    //@ -
    }
}
