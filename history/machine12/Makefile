CXX := clang++
CXXFLAGS := -std=c++17

TARGET := fold_machine
SRCS := fold_machine.cpp

$(TARGET): $(SRCS)
	$(CXX) $(CXXFLAGS) -o $(TARGET) $(SRCS)

.PHONY: clean
clean:
	rm -f $(TARGET)
