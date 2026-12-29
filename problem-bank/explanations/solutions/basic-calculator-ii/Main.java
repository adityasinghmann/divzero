import java.io.*;
import java.util.*;

public class Main {
    static long calculate(String expression) {
        //@ start
        Deque<Long> terms = new ArrayDeque<>();
        long number = 0;
        char sign = '+';
        for (char c : (expression + '+').toCharArray()) {
            //@ digit
            if (Character.isDigit(c)) {
                number = number * 10 + (c - '0');
            } else if (c != ' ') {
                //@ add
                if (sign == '+') terms.push(number);
                else if (sign == '-') terms.push(-number);
                //@ multiply
                else if (sign == '*') terms.push(terms.pop() * number);
                else terms.push(terms.pop() / number);
                //@ next
                sign = c;
                number = 0;
            //@ -
            }
        }
        //@ done
        return terms.stream().mapToLong(Long::longValue).sum();
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        System.out.println(calculate(in.readLine()));
    //@ -
    }
}
